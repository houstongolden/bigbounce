"""Estimate a finite input-band response using archived point controls."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.special import roots_legendre
from scipy.stats import t

from direct_pairs import CHANNELS, GROUPS, K, MESH, TILE
from direct_pairs import FourierStencil, PairLookup, checks
from radial_baseline import setup
from radial_profile import exhaustive_control, pair_phases, read_references

SEED = 20261205678
PILOT_SIZE = 8192
BATCH_SIZE = 4096
REFERENCE_HASHES = (
    'ecffb1ab75793f7eade4f05216ab9491d7a4bf81f9ddecca05836d9ec0e6f930',
    '10aea50202d63e77bc72323d6aabf678a3405b52e57f46fe3dff8b045bb6a98e',
    'b837743216954eb33553cd585f778c95bf64bd83bba82fa7e9990aa7e02d9d02',
    'c64a1f7ada2c5ae0005b3e5139dae066253f21e17d4d65a50f94d8ade420c2bb',
)
EDGES = np.arange(2, 21, 2)*.001
BANDS = np.array([*zip(EDGES[:-1], EDGES[1:], strict=True),
                  (K-.0015, K-.0005), (K-.0005, K+.0005), (K+.0005, K+.0015)])
PRIMARY = [9, 10]


def band_kernel(distance, bands=BANDS):
    midpoint = bands.mean(axis=1)
    halfwidth = (bands[:, 1]-bands[:, 0])/2
    mid_phase = np.outer(distance, midpoint)
    half_phase = np.outer(distance, halfwidth)
    sinc_half = np.sinc(half_phase/np.pi)
    d2 = half_phase**2
    short = abs(half_phase) <= .125
    regular = np.divide(sinc_half-np.cos(half_phase), d2, out=np.zeros_like(d2), where=~short)
    series = 1/3-d2*(1/30-d2*(1/840-d2*(1/45360-d2/3991680)))
    quotient = np.where(short, series, regular)
    # Use halfwidth² and midpoint² explicitly so zero separation needs no division by r².
    answer = 3*(np.cos(mid_phase)*halfwidth**2*quotient +
                midpoint**2*np.sinc(mid_phase/np.pi)*sinc_half)/(3*midpoint**2+halfwidth**2)
    answer[distance == 0] = 1
    return answer


def verify_kernel():
    r = np.r_[0., 1e-9, 1e-4, np.geomspace(.003, 16000, 300)]
    nodes, weights = roots_legendre(64)
    errors = []
    for lo, hi in BANDS:
        k = (hi+lo)/2 + (hi-lo)*nodes/2
        direct = np.sinc(np.outer(r, k)/np.pi) @ (weights*k**2) / np.sum(weights*k**2)
        computed = band_kernel(r, np.array([[lo, hi]]))[:, 0]
        np.testing.assert_allclose(computed, direct, atol=2e-14, rtol=1e-12)
        errors.append(float(max(abs(computed-direct))))
    thin = band_kernel(r, np.array([[K-1e-9, K+1e-9]]))[:, 0]
    thin_error = float(max(abs(thin-np.sinc(K*r/np.pi))))
    assert thin_error < 3e-12
    return {'max_absolute_gauss_legendre_error_by_band':errors, 'thin_band_max_absolute_error':thin_error,
            'maximum_test_separation':float(max(r)), 'tested_separations':len(r)}


def draw(seed, positions, weights, size):
    generator = np.random.default_rng(seed)
    left, right = (coords[generator.choice(len(coords), size=size, p=weight/weight.sum())]
                   for coords, weight in zip(positions, weights, strict=True))
    _, control = pair_phases(left, right)
    exact = band_kernel(np.linalg.norm(left-right, axis=1))
    return left, right, exact, control


def lookup_values(lookup, left, right):
    return np.concatenate([lookup.evaluate(left[begin:begin+TILE], right[begin:begin+TILE])
                           for begin in range(0, len(left), TILE)])


def fit(values, exact, control):
    coefficients = []
    for series in values.T:
        x = series[:, None]*control
        y = series[:, None]*exact
        coefs, _, rank, _ = np.linalg.lstsq(x-x.mean(axis=0), y-y.mean(axis=0), rcond=1e-9)
        assert rank == control.shape[1] and np.all(np.isfinite(coefs))
        coefficients.append(coefs.T)
    return np.stack(coefficients, axis=1)


def evaluate(catalogue, angular, directory, output):
    kernel_controls = verify_kernel()
    anchor, native, positions, weights, peaks = setup(catalogue, angular)
    reference, hashes = read_references(anchor, peaks, directory)
    assert tuple(hashes) == REFERENCE_HASHES
    normalization = weights[0].sum()*weights[1].sum()/native['normalization']/peaks
    seeds = np.random.SeedSequence(SEED).spawn(GROUPS+1)
    pilot = draw(seeds[0], positions, weights, PILOT_SIZE)
    pairs = [draw(seed, positions, weights, BATCH_SIZE) for seed in seeds[1:]]
    stencil = FourierStencil(MESH)
    np.testing.assert_array_equal(stencil.counts*2, native['mode_counts'])
    np.testing.assert_allclose(stencil.centroids, anchor['output_k'], rtol=1e-12)
    miniature, p_small, control_small = exhaustive_control(stencil)
    batches, raw_batches, all_coefficients, validations = [], [], [], []
    for bin_index in range(len(stencil.counts)):
        lookup = PairLookup(bin_index, stencil)
        validation = checks(lookup, stencil, bin_index)
        a, b, _, c_small = miniature
        expected = np.einsum('i,ij,ic->jc', p_small, c_small, lookup.evaluate(a, b))
        np.testing.assert_allclose(expected, control_small[:, :, bin_index], atol=1e-12, rtol=1e-11)
        validation['control_mean_exhaustive_max_absolute_error'] = float(max(abs(expected-control_small[:, :, bin_index]).ravel()))
        validations.append(validation)
        left, right, exact, ctrl = pilot
        beta = fit(lookup_values(lookup, left, right), exact, ctrl)
        all_coefficients.append(beta)
        adjusted, raw = [], []
        for left, right, exact, ctrl in pairs:
            values = lookup_values(lookup, left, right)
            target = (exact.T @ values)/len(values)*normalization
            finite = (ctrl.T @ values)/len(values)*normalization
            adjusted.append(target-np.einsum('bcj,jc->bc', beta, finite-reference[:, :, bin_index]))
            raw.append(target)
        batches.append(adjusted)
        raw_batches.append(raw)
        print(f'Finished 12 input bands for output bin {bin_index+1}/{len(stencil.counts)}', flush=True)
    samples = np.moveaxis(np.array(batches), 0, -1)
    raw_samples = np.moveaxis(np.array(raw_batches), 0, -1)
    means = samples.mean(axis=0)
    errors = samples.std(axis=0, ddof=1)/np.sqrt(GROUPS)
    raw_errors = raw_samples.std(axis=0, ddof=1)/np.sqrt(GROUPS)
    quad, quad_error = means[:, 1:], errors[:, 1:]
    critical = float(t.isf(.05/(2*quad.size), GROUPS-1))
    intervals = np.stack((quad-critical*quad_error, quad+critical*quad_error), axis=-1)
    registered = anchor['primary']['bin_index']
    primary_quad = quad[PRIMARY, :, registered]
    primary_error = quad_error[PRIMARY, :, registered]
    multiplier = float(t.isf(.05/(2*primary_quad.size), GROUPS-1))
    primary_intervals = np.stack((primary_quad-multiplier*primary_error,
                                  primary_quad+multiplier*primary_error), axis=-1)
    covariance = np.cov(samples.reshape(GROUPS, -1), rowvar=False, ddof=1)/GROUPS
    payload = {'scope': 'finite input-band window on one released development mask',
               'bands': BANDS.tolist(), 'weighting': 'uniform Fourier volume',
               'axis_order':['input band','channel','output bin'],'channels': CHANNELS,
               'output_k': anchor['output_k'], 'mesh':MESH, 'seed':SEED, 'pilot_pairs':PILOT_SIZE,
               'validation_pairs':GROUPS*BATCH_SIZE,'batch_count':GROUPS,'control_hashes':hashes,
               'kernel_checks':kernel_controls, 'pair_lookup_checks_by_output_bin':validations,
               'pilot_coefficients_by_output_bin':np.array(all_coefficients).tolist(),
               'estimates':means.tolist(),'standard_errors':errors.tolist(),
               'variance_reduction':((raw_errors/errors)**2).tolist(),
               'full_family_multiplier':critical, 'joint_95_percent_quadrupole_intervals':intervals.tolist(),
               'primary':{'band_indices':PRIMARY,'bin_index':registered,'multiplier':multiplier,
                          'joint_95_percent_intervals':primary_intervals.tolist()},
               'shared_batch_estimates':samples.tolist(),'estimate_covariance':covariance.tolist()}
    with output.open('x') as stream:
        json.dump(payload,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue', type=Path)
    parser.add_argument('angular', type=Path)
    parser.add_argument('directory', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    evaluate(args.catalogue, args.angular, args.directory, args.output)
