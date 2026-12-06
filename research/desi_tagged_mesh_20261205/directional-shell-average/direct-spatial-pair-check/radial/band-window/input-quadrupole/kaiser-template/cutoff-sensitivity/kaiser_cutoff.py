"""Extend the archived linear-template response using the same catalogue pair draws."""

from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from kaiser_window import (
    BATCH_SIZE, BINS_USED, ELLS, EXTRA_HASHES, FourierStencil, GROUPS, MAX_R, MESH,
    OUTPUTS, PILOT_SIZE, SEED, TEMPLATE_HASH, CubicSpline, OutputLookup, draw,
    kernels, lookup_many, preflight, radial, reduce, reference_data, roots_legendre, setup, unit,
)

TAIL = np.array(((.020, .030), (.030, .040), (.040, .060), (.060, .080)))


def spectral_rule(spectrum, order):
    x, g = roots_legendre(order)
    lo, hi = TAIL.T[:, :, None]
    k = (hi + lo) / 2 + (hi - lo) / 2 * x
    weights = g * ((hi - lo) / 2) * k**2 * np.exp(spectrum(np.log(k)))
    assert np.all(np.isfinite(weights)) and np.all(weights > 0)
    return k, weights


def tail_kernels(table):
    spectrum = CubicSpline(np.log(table[:, 0]), np.log(table[:, 1]), extrapolate=False)
    nodes, measure = spectral_rule(spectrum, 192)
    radius = np.arange(0, MAX_R + .125, .125)
    # Chunk the radial evaluation to bound the temporary distance-by-node array.
    sampled = np.concatenate([radial(block, nodes, measure)
                              for block in np.array_split(radius, 65)])
    spline = CubicSpline(radius, sampled, axis=0, extrapolate=False)
    high_nodes, high_measure = spectral_rule(spectrum, 256)
    check = np.r_[0., .001, .03, np.linspace(.14, MAX_R - .13, 719)]
    error = np.max(abs(spline(check) - radial(check, high_nodes, high_measure)))
    mass = measure.sum(axis=1)
    mass_error = np.max(abs(high_measure.sum(axis=1)/mass - 1))
    assert error < 2e-10 and mass_error < 2e-7, (error, mass_error)
    return spline, mass, {'maximum_radial_error': float(error),
                          'maximum_mass_relative_error': float(mass_error)}


def cumulative(component, mass, low, relative):
    channels = np.asarray(relative)
    old_response = np.asarray(low['shared_response_batches'])
    base_mass = np.asarray(low['input_mass_k2_pm'][:9])
    base = np.einsum('mbcgo,b,c->mgo', old_response[:, :9], base_mass, channels) / base_mass.sum()
    np.testing.assert_allclose(base.mean(axis=0), low['kaiser_broadband']['means'], atol=2e-14)
    shell = np.einsum('mbcgo,b,c->mbgo', component, mass, channels) / base_mass.sum()
    change = np.cumsum(shell, axis=1)
    total = base[:, None] + change
    mass_ratios = (base_mass.sum() + np.cumsum(mass)) / base_mass.sum()
    return base, change, total, mass_ratios


def main(catalogue, angular, directory, output):
    model_raw = (directory/'kaiser-template.json').read_bytes()
    base_raw = (directory/'kaiser-window.json').read_bytes()
    model = json.loads(model_raw)
    low = json.loads(base_raw)
    spectrum_path = directory/'kaiser-class/run_00_pk.dat'
    assert sha256(model_raw).hexdigest() == low['template_sha256'] == TEMPLATE_HASH
    assert sha256(spectrum_path.read_bytes()).hexdigest() == model['class_pk_sha256']
    assert low['mesh'] == MESH and low['seed'] == SEED
    assert low['pilot_pairs'] == PILOT_SIZE and low['validation_pairs'] == GROUPS * BATCH_SIZE
    assert low['out_indices'] == list(BINS_USED) and low['output_geometry'] == OUTPUTS
    spline, masses, kernel_checks = tail_kernels(np.loadtxt(spectrum_path))
    print('Tail radial kernels passed the independent quadrature check.', flush=True)
    anchor, native, positions, weights, peaks = setup(catalogue, angular)
    references, hashes = reference_data(directory, anchor, peaks)
    assert list(hashes) == low['control_hashes'] and tuple(hashes[-2:]) == EXTRA_HASHES
    scale = weights[0].sum() * weights[1].sum() / native['normalization'] / peaks[1]
    controls = (references[:, 1] + references[:, 2] * (peaks[2] / peaks[1])) / 2
    probabilities = [w/w.sum() for w in weights]
    lines = [unit(p) for p in positions]
    seeds = np.random.SeedSequence(SEED).spawn(GROUPS + 1)
    pilot = draw(seeds[0], positions, probabilities, lines, spline, PILOT_SIZE)
    samples = [draw(seed, positions, probabilities, lines, spline, BATCH_SIZE) for seed in seeds[1:]]
    baseline_spline, _, _ = kernels(model)
    bridge = [draw(seed, positions, probabilities, lines, baseline_spline, BATCH_SIZE)
              for seed in seeds[1:]]
    del baseline_spline
    stencil = FourierStencil(MESH)
    np.testing.assert_array_equal(stencil.counts * 2, native['mode_counts'])
    np.testing.assert_allclose(stencil.centroids, anchor['output_k'], rtol=1e-12)
    checks, bins = [], []
    paired_replay_max_error = None
    for index in BINS_USED:
        lookup = OutputLookup(index, stencil)
        checks.append(preflight(lookup, stencil, index))
        a, b, target, control = pilot
        q = lookup_many(lookup, a, b)[:, [0, 2]]
        x = control * q[:, 0, None]
        y = (target[:, :, :, None] * q[:, None, None, :]).reshape(len(a), -1)
        beta, _, rank, _ = np.linalg.lstsq(x - x.mean(axis=0), y - y.mean(axis=0), rcond=1e-9)
        assert rank == control.shape[1] and np.all(np.isfinite(beta))
        batches = []
        baseline_replayed = []
        for sample, base_sample in zip(samples, bridge, strict=True):
            a, b, target, control = sample
            q = lookup_many(lookup, a, b)[:, [0, 2]]
            predicted = np.einsum('nbl,ng->blg', target, q) / len(a) * scale
            centered = control.T @ q[:, 0] / len(a) * scale - controls[:, index]
            batches.append(predicted - (centered @ beta).reshape(len(TAIL), len(ELLS), len(OUTPUTS)))
            if index == BINS_USED[1]:
                base_a, base_b, base_target, base_control = base_sample
                np.testing.assert_array_equal(a, base_a)
                np.testing.assert_array_equal(b, base_b)
                np.testing.assert_array_equal(control, base_control)
                previous = np.einsum('nbl,ng->blg', base_target, q) / len(a) * scale
                old_beta = np.asarray(low['frozen_beta_by_output_bin'][1])
                previous -= (centered @ old_beta).reshape(previous.shape)
                baseline_replayed.append(previous)
        if baseline_replayed:
            archived = np.asarray(low['shared_response_batches'])[..., 1]
            paired_replay_max_error = float(np.max(abs(np.asarray(baseline_replayed) - archived)))
            assert paired_replay_max_error < 1e-13
        bins.append(batches)
        print(f'Completed cutoff response for output bin {index + 1}/9.', flush=True)
    component = np.moveaxis(np.asarray(bins), 0, -1)
    relative = model['relative_coefficients']
    base, change, total, ratio = cumulative(component, masses, low, relative)
    record = {
        'scope': 'Fixed linear cross-Kaiser template on one released 96-cubed development mask.',
        'base_sha256': sha256(base_raw).hexdigest(), 'template_sha256': TEMPLATE_HASH,
        'spectrum_sha256': model['class_pk_sha256'], 'seed': SEED, 'batch_count': GROUPS,
        'pilot_pairs': PILOT_SIZE, 'validation_pairs': GROUPS * BATCH_SIZE,
        'mesh': MESH, 'tail_bands': TAIL.tolist(), 'tail_band_mass': masses.tolist(),
        'output_geometry': OUTPUTS, 'output_k': low['output_k'],
        'relative_coefficients': relative, 'cutoff_to_baseline_mass': ratio.tolist(),
        'radial_checks': kernel_checks, 'output_checks': checks,
        'paired_replay_max_error': paired_replay_max_error,
        'tail_response_batches': component.tolist(),
        'baseline_batches': base.tolist(), 'paired_changes': reduce(change),
        'totals_original_mass': reduce(total),
        'totals_cutoff_mass': reduce(total / ratio[None, :, None, None]),
    }
    with output.open('x') as target:
        json.dump(record, target, indent=2, allow_nan=False)
        target.write('\n')


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
