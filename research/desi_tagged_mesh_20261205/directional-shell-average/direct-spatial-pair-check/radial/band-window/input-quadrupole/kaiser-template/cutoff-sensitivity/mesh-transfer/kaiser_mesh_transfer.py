"""Compare the archived broadband DESI response under paired mesh refinement."""

from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from scipy.fft import irfftn

from dense_wave import BOX
from kaiser_cutoff import tail_kernels
from kaiser_window import (
    BATCH_SIZE, BINS_USED, EXTRA_HASHES, FourierStencil, GROUPS, MESH, OUTPUTS,
    PILOT_SIZE, SEED, TEMPLATE_HASH, draw, kernels, lookup_many, preflight, reduce,
    reference_data, setup, unit,
)
from output_p2_sightline import OutputLookup
from test_weighted_interlace import BINS

MESHES = (96, 128, 256)
TARGETS = ('through 0.020', 'through 0.080', '0.080 minus 0.020',
           'lower monopole', 'upper monopole', 'lower full', 'upper full')
CONTRASTS = ('128 minus 96', '256 minus 96', '256 minus 128')


class FineOutputLookup(OutputLookup):
    """Compile each compensated Fourier kernel on the refined interlaced grid."""

    def __init__(self, bin_index, stencil, mesh):
        self.extent = 2 * mesh
        self.step = BOX / self.extent
        selected = BINS == bin_index
        physical = stencil.k[selected]
        wave = np.rint(physical * BOX / (2 * np.pi)).astype(int)
        np.testing.assert_allclose(physical, wave * (2 * np.pi / BOX), rtol=1e-14, atol=1e-15)
        both = np.concatenate((wave, -wave))
        hemisphere = both[:, 2] >= 0
        index = tuple((both[hemisphere] % self.extent).T)
        mode_weight = 1 / (2 * len(physical) * stencil.compensation[selected])
        moments = np.column_stack((np.ones(len(wave)), stencil.ell2[selected]))
        self.kernels = []
        for moment in moments.T:
            frequency = np.zeros((self.extent, self.extent, self.extent // 2 + 1))
            frequency[index] = np.tile(mode_weight * moment, 2)[hemisphere]
            grid = irfftn(frequency, s=(self.extent,) * 3, axes=(0, 1, 2))
            grid *= self.extent**3
            self.kernels.append(grid.ravel())


def targets(low, tail, low_mass, tail_mass, coeff):
    baseline = np.einsum('...bl,b,l->...', low[..., :9, :], low_mass, coeff)/low_mass.sum()
    increment = np.einsum('...bl,b,l->...', tail, tail_mass, coeff)/low_mass.sum()
    narrow = low[..., 9:, :]
    full = narrow @ coeff
    return np.concatenate((np.stack((baseline, baseline+increment, increment), axis=-1),
                           narrow[..., 0], full), axis=-1)


def archive_targets(prior, tail, low_mass, tail_mass, coeff):
    low = np.asarray(prior['shared_response_batches']).transpose(0, 3, 4, 1, 2)
    high = np.asarray(tail['tail_response_batches']).transpose(0, 3, 4, 1, 2)
    return targets(low, high, low_mass, tail_mass, coeff).transpose(0, 3, 1, 2)


def sample(seed, positions, probabilities, lines, base, tail, size, low_mass, tail_mass, coeff):
    a, b, low, control = draw(seed, positions, probabilities, lines, base, size)
    ta, tb, high, tc = draw(seed, positions, probabilities, lines, tail, size)
    for first, second in ((a, ta), (b, tb), (control, tc)):
        np.testing.assert_array_equal(first, second)
    return a, b, targets(low, high, low_mass, tail_mass, coeff), control


def relative_fit(control, model, lookup):
    predictor = control * lookup[:, 0, None]
    design = predictor - predictor.mean(axis=0)
    response = (model[:, :, None] * lookup[:, None, :]).reshape(len(model), -1)
    beta, _, rank, _ = np.linalg.lstsq(design, response-response.mean(axis=0), rcond=1e-9)
    assert rank == control.shape[1] and np.all(np.isfinite(beta))
    return beta


def main(catalogue, angular, directory, output):
    template_raw = (directory/'kaiser-template.json').read_bytes()
    prior_raw = (directory/'kaiser-window.json').read_bytes()
    tail_raw = (directory/'kaiser-cutoff.json').read_bytes()
    model, prior, tail = map(json.loads, (template_raw, prior_raw, tail_raw))
    assert sha256(template_raw).hexdigest() == prior['template_sha256'] == tail['template_sha256'] == TEMPLATE_HASH
    assert sha256(prior_raw).hexdigest() == tail['base_sha256'] and prior['seed'] == tail['seed'] == SEED
    assert tail['paired_replay_max_error'] == 0.0
    assert MESHES[0] == MESH == prior['mesh'] == tail['mesh']
    spectrum = directory/'kaiser-class/run_00_pk.dat'
    assert sha256(spectrum.read_bytes()).hexdigest() == model['class_pk_sha256'] == tail['spectrum_sha256']
    base_spline, base_mass, base_checks = kernels(model)
    tail_spline, tail_mass, tail_checks = tail_kernels(np.loadtxt(spectrum))
    np.testing.assert_array_equal(base_mass, prior['input_mass_k2_pm'])
    np.testing.assert_array_equal(tail_mass, tail['tail_band_mass'])
    print('Recreated both radial kernels and input masses.', flush=True)
    coeff = np.asarray(model['relative_coefficients'])
    old = archive_targets(prior, tail, base_mass[:9], tail_mass, coeff)
    np.testing.assert_allclose(old[:, 0], tail['baseline_batches'], rtol=1e-13, atol=1e-14)
    anchor, native, positions, weights, peaks = setup(catalogue, angular)
    references, hashes = reference_data(directory, anchor, peaks)
    assert list(hashes) == prior['control_hashes'] and tuple(hashes[-2:]) == EXTRA_HASHES
    scale = weights[0].sum() * weights[1].sum() / native['normalization'] / peaks[1]
    controls = (references[:, 1] + references[:, 2] * (peaks[2] / peaks[1])) / 2
    probabilities = [w/w.sum() for w in weights]
    lines = [unit(p) for p in positions]
    seeds = np.random.SeedSequence(SEED).spawn(GROUPS + 1)

    def samples(seed, size):
        return sample(seed, positions, probabilities, lines, base_spline, tail_spline,
                      size, base_mass[:9], tail_mass, coeff)

    pilot = samples(seeds[0], PILOT_SIZE)
    validation = [samples(seed, BATCH_SIZE) for seed in seeds[1:]]
    stencils = {mesh: FourierStencil(mesh) for mesh in MESHES}
    for stencil in stencils.values():
        np.testing.assert_array_equal(stencil.counts * 2, native['mode_counts'])
        np.testing.assert_allclose(stencil.centroids, anchor['output_k'], rtol=1e-12)
        np.testing.assert_array_equal(stencil.k, stencils[96].k)
    checks, contrasts, bridge = [], [], []
    for out, index in enumerate(BINS_USED):
        coarse = OutputLookup(index, stencils[96])
        a, b, prediction, ctl = pilot
        q_old = lookup_many(coarse, a, b)[:, [0, 2]]
        b_global = relative_fit(ctl, prediction, q_old)
        cached = []
        for a, b, prediction, ctl in validation:
            q = lookup_many(coarse, a, b)[:, [0, 2]]
            centered = ctl.T @ q[:, 0] / len(a) * scale - controls[:, index]
            cached.append((q, centered))
        replay = [prediction.T @ q / len(a) * scale - (centered @ b_global).reshape(-1, 2)
                  for (a, b, prediction, ctl), (q, centered) in zip(validation, cached, strict=True)]
        coarse_error = float(np.max(abs(np.asarray(replay) - old[..., out])))
        assert coarse_error < 3e-13, coarse_error
        bridge.append(coarse_error)
        del coarse
        by_mesh = []
        for mesh in MESHES[1:]:
            stencil = stencils[mesh]
            fine = FineOutputLookup(index, stencil, mesh)
            checks.append({'mesh':mesh, 'bin_index':index, **preflight(fine, stencil, index)})
            a, b, prediction, ctl = pilot
            q_change = lookup_many(fine, a, b)[:, [0, 2]] - q_old
            predictor = ctl * q_old[:, 0, None]
            x = predictor - predictor.mean(axis=0)
            y = (prediction[:, :, None] * q_change[:, None, :]).reshape(len(a), -1)
            beta, _, rank, _ = np.linalg.lstsq(x, y-y.mean(axis=0), rcond=1e-9)
            assert rank == ctl.shape[1] and np.all(np.isfinite(beta))
            estimates = []
            for (a, b, prediction, ctl), (q, centered) in zip(validation, cached, strict=True):
                dq = lookup_many(fine, a, b)[:, [0, 2]] - q
                estimates.append(prediction.T @ dq / len(a) * scale - (centered @ beta).reshape(-1, 2))
            by_mesh.append(estimates)
            del fine
            print(f'Completed {mesh}³ at output bin {index+1}/9.', flush=True)
        contrasts.append(by_mesh)
    deltas = np.asarray(contrasts).transpose(1,2,3,4,0)
    totals = np.concatenate((old[None], old[None]+deltas), axis=0)
    delta = np.concatenate((deltas, (deltas[1]-deltas[0])[None]), axis=0)
    np.testing.assert_allclose(delta[:, :, 2], delta[:, :, 1]-delta[:, :, 0], atol=1e-13)
    rows = {
        'mesh_broadband': reduce(totals[:, :, :3].swapaxes(0,1)),
        'paired_broadband': reduce(delta[:, :, :3].swapaxes(0,1)),
        'registered_narrow': reduce(totals[:, :, 3:, :, 1].swapaxes(0,1)),
    }
    record = {
        'mesh_sizes':MESHES, 'box_mpc_over_h':BOX, 'axis_nyquist':[m*np.pi/BOX for m in MESHES],
        'output_k':prior['output_k'], 'output_geometry':OUTPUTS, 'targets':TARGETS,
        'contrast_names':CONTRASTS, 'seed':SEED, 'pilot_pairs':PILOT_SIZE,
        'validation_pairs':GROUPS*BATCH_SIZE, 'batch_count':GROUPS,
        'source_sha256':{'base':sha256(prior_raw).hexdigest(), 'cutoff':sha256(tail_raw).hexdigest(),
                         'template':TEMPLATE_HASH}, 'coarse_replay_errors':bridge,
        'radial_checks':[base_checks,tail_checks], 'lookup_checks':checks,
        'absolute_batches':totals.tolist(), 'paired_batches':delta.tolist(), **rows,
    }
    with output.open('x') as target:
        json.dump(record,target,indent=2,allow_nan=False)
        target.write('\n')


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
