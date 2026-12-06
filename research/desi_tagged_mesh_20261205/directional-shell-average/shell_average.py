"""Exhaustive periodic directional average on two fixed input radii."""
import argparse
import hashlib
from itertools import product
import json
from math import isqrt
from pathlib import Path

from mpi4py import MPI
import numpy as np

from dense_wave import BOX, REGION, DenseOperator
from confirm_sgc_low import NATIVE_SHA256, bind_inputs, bind_lrg, read_selection
from lrg_qso_native import fft_catalog
from paired_fits_intake import ROLES

DIRECTIONS = {10: (3, 1, 0), 214: (13, 6, 3)}
MIXTURES = ((1, 0), (0, 1), (1, 1), (.35, .65))
TOLERANCE = 1e-10


def modes(radius_squared):
    limit = isqrt(radius_squared)
    all_modes = [vector for vector in product(range(-limit, limit + 1), repeat=3)
                 if sum(value**2 for value in vector) == radius_squared]
    canonical = [vector for vector in all_modes if next(value for value in vector if value) > 0]
    assert len(all_modes) == len(canonical) * 2
    return canonical


def peak_relative(left, right):
    return np.max(abs(left - right), axis=-1) / np.max(abs(left), axis=-1)


def phase_sum(op, positions, weights, normalization, vector, phase=0.0):
    wave = 2 * np.pi * np.array(vector) / BOX
    angle = [coords @ wave + phase for coords in positions]
    spectra = sum(op.measure(positions, [weight * transform(theta)
                                           for weight, theta in zip(weights, angle)], normalization)
                  for transform in (np.cos, np.sin))
    np.testing.assert_allclose(spectra[0, 0], spectra[1, 0],
                               rtol=0, atol=TOLERANCE * max(abs(spectra[0, 0])))
    return np.stack((spectra[0, 0], spectra[0, 1], spectra[1, 1]))


def shell_case(op, positions, weights, normalization, archive, radius_squared):
    representative = DIRECTIONS[radius_squared]
    shell_modes = modes(radius_squared)
    assert len(shell_modes) == {10: 12, 214: 36}[radius_squared]
    archive_curve = next(wave['candidate'] for wave in archive['waves']
                         if tuple(wave['wave']) == representative)
    archive_curve = np.array(archive_curve)[[0, 0, 1], [0, 1, 1]]
    curves = []
    for index, vector in enumerate(shell_modes, start=1):
        curves.append(phase_sum(op, positions, weights, normalization, vector))
        if index == len(shell_modes) or index % 12 == 0:
            print(f'mesh={op.n} radius_squared={radius_squared} directions={index}/{len(shell_modes)}', flush=True)
    spectra = np.array(curves)
    single = spectra[shell_modes.index(representative)]
    changed_phase = phase_sum(op, positions, weights, normalization, representative, phase=np.pi/7)
    archive_error = peak_relative(archive_curve, single)
    rotation_error = peak_relative(single, changed_phase)
    assert max(archive_error) < TOLERANCE
    assert max(rotation_error) < TOLERANCE
    mean = spectra.mean(axis=0)
    rms = np.sqrt(np.mean((spectra - mean)**2, axis=(0, 2))) / np.max(abs(mean), axis=-1)
    return {'radius_squared': radius_squared, 'input_k': 2*np.pi*np.sqrt(radius_squared)/BOX,
            'mode_count_including_conjugates': len(shell_modes)*2,
            'representative': representative, 'directions': shell_modes,
            'archive_error': archive_error.tolist(), 'rotation_error': rotation_error.tolist(),
            'mean_template': mean.tolist(), 'single_direction_template': single.tolist(),
            'representative_difference_relative_to_shell_peak': peak_relative(mean, single).tolist(),
            'rms_directional_spread_relative_to_shell_peak': rms.tolist()}


def fits(shells):
    mean = np.array([shell['mean_template'] for shell in shells])
    single = np.array([shell['single_direction_template'] for shell in shells])
    channel_scale = np.max(abs(mean), axis=(0, 2))
    target = (mean / channel_scale[None, :, None]).reshape(2, -1).T
    sparse = (single / channel_scale[None, :, None]).reshape(2, -1).T
    rows = []
    for truth in MIXTURES:
        spectrum = target @ truth
        full = np.linalg.lstsq(target, spectrum, rcond=None)[0]
        wrong = np.linalg.lstsq(sparse, spectrum, rcond=None)[0]
        np.testing.assert_allclose(full, truth, atol=TOLERANCE, rtol=0)
        residual = np.linalg.norm(sparse @ wrong - spectrum) / np.linalg.norm(spectrum)
        rows.append({'truth': truth, 'exhaustive_fit': full.tolist(),
                     'single_direction_fit': wrong.tolist(),
                     'relative_single_direction_residual': float(residual)})
    return {'condition_numbers': [float(np.linalg.cond(template)) for template in (target, sparse)],
            'fits': rows}


def main(catalogue, archive_path, output, mesh):
    assert MPI.COMM_WORLD.size == 1
    native_bytes = (catalogue/'lrg-qso-native-results.json').read_bytes()
    archive_bytes = archive_path.read_bytes()
    archive = json.loads(archive_bytes)
    assert hashlib.sha256(native_bytes).hexdigest() == NATIVE_SHA256 == archive['native_receipt_sha256']
    native = json.loads(native_bytes)['regions'][REGION]['spectra']['qso_lrg']
    norm = archive['fixed_96_normalization']
    assert norm == native['normalization']
    op = DenseOperator(mesh)
    np.testing.assert_array_equal(op.counts, native['mode_counts'])
    np.testing.assert_allclose(op.k_mean, native['k'], rtol=1e-12)
    _, qso = bind_inputs(catalogue)
    _, lrg = bind_lrg(catalogue, catalogue/'mock1-lrg-official.json')
    samples = [fft_catalog({role: read_selection(paths['SGC'][role])['low'] for role in ROLES})
               for paths in (qso, lrg)]
    positions = [sample[2] for sample in samples]
    weights = [sample[3] * sample[1].sum()/sample[3].sum() for sample in samples]
    shells = [shell_case(op, positions, weights, norm, archive['regions'][str(mesh)], radius)
              for radius in DIRECTIONS]
    record = {'scope': 'two exact periodic integer-lattice input shells on released mock-1 SGC low mask',
              'mesh': mesh, 'box': BOX, 'native_receipt_sha256': NATIVE_SHA256,
              'source_template_sha256': hashlib.sha256(archive_bytes).hexdigest(),
              'channels': ['P0', 'P2 QSO first', 'P2 LRG first'],
              'output_k': op.k_mean.tolist(), 'shells': shells, 'diagnostic': fits(shells)}
    with output.open('x') as stream:
        json.dump(record, stream, indent=2, allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue', type=Path)
    parser.add_argument('archive', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--mesh', required=True, type=int, choices=(96,128))
    args = parser.parse_args()
    main(args.catalogue, args.archive, args.output, args.mesh)
