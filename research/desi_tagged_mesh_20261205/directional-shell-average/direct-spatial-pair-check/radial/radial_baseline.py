"""Compute fixed order-17 reference responses at the registered radii."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from mpi4py import MPI
import numpy as np

from angular_average import rule
from confirm_sgc_low import NATIVE_SHA256, bind_inputs, bind_lrg, read_selection
from dense_wave import BOX, REGION, DenseOperator
from direct_pairs import ANGLE_DIGEST, K, MESH
from lrg_qso_native import fft_catalog
from paired_fits_intake import ROLES
from shell_average import phase_sum

RADII = (2*np.pi*np.sqrt(10)/BOX, K-.001, K, K+.001)


def setup(catalogue, angular):
    assert MPI.COMM_WORLD.size == 1
    source = angular.read_bytes()
    assert sha256(source).hexdigest() == ANGLE_DIGEST
    anchor = json.loads(source)
    raw = (catalogue/'lrg-qso-native-results.json').read_bytes()
    assert sha256(raw).hexdigest() == NATIVE_SHA256 == anchor['native_receipt_sha256']
    native = json.loads(raw)['regions'][REGION]['spectra']['qso_lrg']
    _, qso = bind_inputs(catalogue)
    _, lrg = bind_lrg(catalogue, catalogue/'mock1-lrg-official.json')
    catalogues = [fft_catalog({role: read_selection(paths['SGC'][role])['low'] for role in ROLES})
                  for paths in (qso, lrg)]
    positions = [sample[2] for sample in catalogues]
    weights = [sample[3]*sample[1].sum()/sample[3].sum() for sample in catalogues]
    assert all(weight.min() > 0 for weight in weights)
    peaks = np.array(anchor['primary']['reference_peaks'])
    return anchor, native, positions, weights, peaks


def main(catalogue, angular, index, output):
    anchor, native, positions, weights, peaks = setup(catalogue, angular)
    radius = RADII[index]
    assert index in (0, 1, 3)
    operator = DenseOperator(MESH)
    np.testing.assert_array_equal(operator.counts, native['mode_counts'])
    np.testing.assert_allclose(operator.k_mean, anchor['output_k'], rtol=1e-12)
    angular_nodes, coefficients = rule(17, False)
    responses = []
    for node_index, node in enumerate(angular_nodes, start=1):
        responses.append(phase_sum(operator, positions, weights, native['normalization'],
                                   node * (radius * BOX / (2*np.pi))))
        if node_index % 15 == 0 or node_index == len(angular_nodes):
            print(f'Radial index {index} angular nodes {node_index}/{len(angular_nodes)}', flush=True)
    baseline = np.einsum('n,ncb->cb', coefficients, responses)/peaks[:, None]
    with output.open('x') as stream:
        json.dump({'radius_index': index, 'input_k': float(radius), 'angular_order': 17,
                   'anchor_sha256': ANGLE_DIGEST, 'native_receipt_sha256': NATIVE_SHA256,
                   'output_k': anchor['output_k'], 'normalized_reference': baseline.tolist()},
                  stream, indent=2, allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue', type=Path)
    parser.add_argument('angular', type=Path)
    parser.add_argument('index', type=int)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    main(args.catalogue, args.angular, args.index, args.output)
