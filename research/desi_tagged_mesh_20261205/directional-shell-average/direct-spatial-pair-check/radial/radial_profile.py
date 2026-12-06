"""Estimate the four-radius DESI response and joint pair covariance."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.stats import t

from direct_pairs import ANGLE_DIGEST, CHANNELS, GROUPS, MESH, PER_GROUP, PILOT, TILE
from direct_pairs import FourierStencil, PairLookup, checks, sample
from radial_baseline import RADII, rule, setup
from test_weighted_interlace import BINS

SEED = 20261205677


def pair_phases(left, right):
    size = len(left)
    difference = left-right
    exact = np.sinc(np.outer(np.linalg.norm(difference, axis=1), RADII)/np.pi)
    points, coefficients = rule(17, False)
    finite = np.empty_like(exact)
    for start in range(0, size, TILE):
        block = slice(start, start+TILE)
        phases = difference[block] @ points.T
        finite[block] = np.cos(phases[:, :, None]*RADII).transpose(0, 2, 1) @ coefficients
    return exact, finite


def draw(seed, positions, weights, size):
    generator = np.random.default_rng(seed)
    left, right = (coords[generator.choice(len(coords), size=size, p=weight/weight.sum())]
                   for coords, weight in zip(positions, weights, strict=True))
    return left, right, *pair_phases(left, right)


def exhaustive_control(stencil):
    """Use weighted field sums and include a cross-catalogue coincident pair."""
    left = np.array([[150., 220., 280.], [-2400., 1700., 1150.], [480.2, -236.6, 1390.6]])
    right = np.array([[150., 220., 280.], [2150., -2100., 860.], [-350.1, 600.2, 1510.6]])
    wa, wb = np.array([.8, .45, 1.1]), np.array([1., .4, .22])
    fa, fb = [np.array([stencil.fields(point, (0, 0, 0)) for point in positions])
              for positions in (left, right)]
    node, coeff = rule(17, False)
    dense = []
    for radius in RADII:
        curves = []
        for direction in node:
            total = 0
            for transform in (np.cos, np.sin):
                a0, a2 = np.einsum('i,ilm->lm', wa*transform(left @ (radius*direction)), fa)
                b0, b2 = np.einsum('i,ilm->lm', wb*transform(right @ (radius*direction)), fb)
                total = total + np.array([
                    np.bincount(BINS, weights=term.real/stencil.compensation)/stencil.counts
                    for term in (a0*b0.conj(), a2*b0.conj(), b2*a0.conj())])
            curves.append(total)
        dense.append(np.einsum('i,icb->cb', coeff, curves)/(wa.sum()*wb.sum()))
    a = np.repeat(left, len(right), axis=0)
    b = np.tile(right, (len(left), 1))
    probabilities = np.outer(wa/wa.sum(), wb/wb.sum()).ravel()
    exact, finite = pair_phases(a, b)
    assert np.all(exact[0] == 1.)
    np.testing.assert_allclose(finite[0], 1., atol=1e-14)
    return (a, b, exact, finite), probabilities, np.array(dense)


def components(lookup, left, right, exact, finite):
    values = np.concatenate([lookup.evaluate(left[start:start+TILE], right[start:start+TILE])
                             for start in range(0, len(left), TILE)])
    return values[:, None, :]*exact[:, :, None], values[:, None, :]*finite[:, :, None]


def read_references(anchor, peaks, directory):
    references = []
    hashes = []
    for index, radius in enumerate(RADII):
        if index == 2:
            references.append(np.array(anchor['quadratures'][1]['curve'])/peaks[:, None])
            hashes.append(ANGLE_DIGEST)
            continue
        path = directory/f'radial-reference-{index}.json'
        data = path.read_bytes()
        record = json.loads(data)
        assert record['radius_index'] == index and record['input_k'] == radius
        assert record['anchor_sha256'] == ANGLE_DIGEST and record['angular_order'] == 17
        assert record['native_receipt_sha256'] == anchor['native_receipt_sha256']
        assert record['output_k'] == anchor['output_k']
        references.append(np.array(record['normalized_reference']))
        hashes.append(sha256(data).hexdigest())
    return np.stack(references), hashes


def solve(catalogue, angular, directory, output):
    anchor, native, positions, weights, peaks = setup(catalogue, angular)
    reference, reference_hashes = read_references(anchor, peaks, directory)
    normalization = weights[0].sum()*weights[1].sum()/native['normalization']/peaks
    seeds = np.random.SeedSequence(SEED).spawn(GROUPS+1)
    pilot = draw(seeds[0], positions, weights, PILOT)
    pairs = [draw(seed, positions, weights, PER_GROUP) for seed in seeds[1:]]
    stencil = FourierStencil(MESH)
    np.testing.assert_array_equal(stencil.counts*2, native['mode_counts'])
    np.testing.assert_allclose(stencil.centroids, anchor['output_k'], rtol=1e-12)
    miniature, probability, expected_control = exhaustive_control(stencil)
    batches, raw_batches, control_batches, coefficients, controls = [], [], [], [], []
    for index in range(len(stencil.counts)):
        lookup = PairLookup(index, stencil)
        checks_for_bin = checks(lookup, stencil, index)
        _, enumerated = components(lookup, *miniature)
        full_pair_mean = np.einsum('i,irc->rc', probability, enumerated)
        np.testing.assert_allclose(full_pair_mean, expected_control[:, :, index], atol=1e-12, rtol=1e-11)
        checks_for_bin['finite_control_exhaustive_max_absolute_error'] = float(
            np.max(abs(full_pair_mean-expected_control[:, :, index])))
        controls.append(checks_for_bin)
        if index == anchor['primary']['bin_index']:
            direct_pilot = [x[:, 2, :] for x in components(lookup, *pilot)]
            old_pilot = sample(np.random.default_rng(seeds[0]), positions, weights, lookup, PILOT)
            np.testing.assert_allclose(direct_pilot, old_pilot, atol=1e-14, rtol=1e-12)
        target, finite = components(lookup, *pilot)
        a, b = target-target.mean(axis=0), finite-finite.mean(axis=0)
        control_ss = (b*b).sum(axis=0)
        assert np.all(control_ss > 0) and np.all(np.isfinite(control_ss))
        beta = (a*b).sum(axis=0)/control_ss
        coefficients.append(beta)
        adjusted, raw, sampled_control = [], [], []
        for pair_set in pairs:
            target, finite = components(lookup, *pair_set)
            adjusted.append((target-beta*finite).mean(axis=0)*normalization +
                            beta*reference[:, :, index])
            raw.append(target.mean(axis=0)*normalization)
            sampled_control.append(finite.mean(axis=0)*normalization)
        control_batches.append(sampled_control)
        batches.append(adjusted)
        raw_batches.append(raw)
        print(f'Completed all four radii for output bin {index+1}/{len(stencil.counts)}', flush=True)
    batch = np.moveaxis(np.array(batches), 0, -1)
    raw = np.moveaxis(np.array(raw_batches), 0, -1)
    sampled = np.moveaxis(np.array(control_batches), 0, -1)
    control_errors = sampled.std(axis=0, ddof=1)/np.sqrt(GROUPS)
    control_difference_se = (sampled.mean(axis=0)-reference)/control_errors
    means = batch.mean(axis=0)
    errors = batch.std(axis=0, ddof=1)/np.sqrt(GROUPS)
    raw_errors = raw.std(axis=0, ddof=1)/np.sqrt(GROUPS)
    quad = means[:, 1:, :]
    quad_error = errors[:, 1:, :]
    critical = float(t.isf(.05/(2*quad.size), GROUPS-1))
    intervals = np.stack((quad-critical*quad_error, quad+critical*quad_error), axis=-1)
    covariance = np.cov(batch.reshape(GROUPS, -1), rowvar=False, ddof=1)/GROUPS
    payload = {'scope': 'four point input radii by nine output bins on one released development mask',
               'axis_order': ['input radius', 'channel', 'output bin'],
               'mesh': MESH, 'channels': CHANNELS, 'input_k': RADII, 'output_k': anchor['output_k'],
               'seed': SEED, 'pilot_pairs': PILOT, 'validation_pairs': GROUPS*PER_GROUP,
               'batch_count': GROUPS, 'order_17_reference_sha256_by_radius': reference_hashes,
               'fixed_reference_peaks': peaks.tolist(), 'order_17_reference': reference.tolist(),
               'pilot_coefficients_by_output_bin': np.array(coefficients).tolist(),
               'lookup_controls_by_bin': controls,
               'sampled_control_minus_reference_in_mc_se': control_difference_se.tolist(),
               'estimates': means.tolist(), 'standard_errors': errors.tolist(),
               'variance_reduction': ((raw_errors/errors)**2).tolist(),
               'approx_joint_95_percent_multiplier': critical,
               'joint_95_percent_quadrupole_intervals': intervals.tolist(),
               'sample_batch_estimates': batch.tolist(), 'sample_estimate_covariance': covariance.tolist()}
    with output.open('x') as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue', type=Path)
    parser.add_argument('angular', type=Path)
    parser.add_argument('directory', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    solve(args.catalogue, args.angular, args.directory, args.output)
