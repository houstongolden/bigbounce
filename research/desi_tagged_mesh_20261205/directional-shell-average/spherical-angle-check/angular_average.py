"""Approximate the spherical average of the frozen DESI survey response."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from mpi4py import MPI
import numpy as np
from scipy.integrate import lebedev_rule
from scipy.spatial.transform import Rotation

from dense_wave import BOX, REGION, DenseOperator
from confirm_sgc_low import NATIVE_SHA256, bind_inputs, bind_lrg, read_selection
from lrg_qso_native import fft_catalog
from paired_fits_intake import ROLES
from shell_average import peak_relative, phase_sum

REFERENCE_DIGEST = 'a781dbc59ca39c4169c5cd2d40304c2f1479e8e343955aafed19e1f9874b84c3'
RADIUS = np.sqrt(214)
BIN = 0.011055702375346097
REPRESENTATIVE = (13, 6, 3)
ROTATION = Rotation.from_rotvec(.731 * np.array([1, 2, 3]) / np.sqrt(14))
RULES = ((11, False), (17, False), (17, True))
CHANNELS = ('P0', 'P2 QSO first', 'P2 LRG first')


def canonical_point(point):
    sign = next(np.sign(value) for value in point if abs(value) > 1e-13)
    return tuple(np.round(sign * point, 13))


def rule(order, rotated):
    points, weights = lebedev_rule(order)
    points = points.T
    if rotated:
        points = ROTATION.apply(points)
    np.testing.assert_allclose(np.linalg.norm(points, axis=1), 1, rtol=0, atol=1e-14)
    np.testing.assert_allclose(weights.sum(), 4*np.pi, rtol=1e-14)
    assert all(weights > 0)
    pairs = {}
    for point, weight in zip(points, weights):
        pairs.setdefault(canonical_point(point), []).append((point, weight))
    directions = []
    pair_weights = []
    for pair in pairs.values():
        assert len(pair) == 2
        (first, w1), (second, w2) = pair
        np.testing.assert_allclose(first + second, 0, atol=1e-13, rtol=0)
        np.testing.assert_allclose(w1, w2, atol=1e-14, rtol=0)
        directions.append(first)
        pair_weights.append((w1 + w2)/(4*np.pi))
    directions, pair_weights = np.array(directions), np.array(pair_weights)
    np.testing.assert_allclose(pair_weights.sum(), 1, atol=1e-14, rtol=0)
    moments = directions.T @ (pair_weights[:, None] * directions)
    np.testing.assert_allclose(moments, np.eye(3)/3, atol=1e-14, rtol=0)
    return directions, pair_weights


def analytic_checks(points, weights):
    # The exact directional average of cos(k n · delta) is sinc(k |delta| / pi).
    offsets = np.array([[1,0,0], [1,1,0], [1,2,3]], dtype=float)
    offsets /= np.linalg.norm(offsets, axis=1)[:, None]
    records = []
    for scale in (2, 10, 30, 60):
        observed = weights @ np.cos(points @ (offsets.T * scale))
        expected = np.sinc(scale/np.pi)
        maximum = float(np.max(abs(observed-expected)))
        if scale == 2:
            assert maximum < 1e-8
        records.append({'kr':scale,'exact':float(expected),'estimates':observed.tolist(),
                        'max_absolute_error':maximum})
    return records


def average(op, positions, weights, norm, quadrature, rotate, cache):
    points, coefficients = rule(quadrature, rotate)
    curves = []
    for index, n in enumerate(points, start=1):
        key = canonical_point(n)
        if key not in cache:
            cache[key] = phase_sum(op, positions, weights, norm, n*RADIUS)
        curves.append(cache[key])
        if index % 15 == 0 or index == len(points):
            print(f'order={quadrature} rotated={rotate} pairs={index}/{len(points)}', flush=True)
    values = np.einsum('n,ncb->cb', coefficients, np.array(curves))
    return {'order':quadrature,'rotated':rotate,'nodes_including_conjugates':2*len(points),
            'curve':values.tolist(),'analytic_pair_controls':analytic_checks(points, coefficients)}


def main(catalogue, exact, output):
    assert MPI.COMM_WORLD.size == 1
    reference = exact.read_bytes()
    assert sha256(reference).hexdigest() == REFERENCE_DIGEST
    anchor = json.loads(reference)
    assert tuple(anchor['channels']) == CHANNELS
    high = next(shell for shell in anchor['shells'] if shell['radius_squared'] == 214)
    assert high['representative'] == list(REPRESENTATIVE)
    raw = (catalogue/'lrg-qso-native-results.json').read_bytes()
    assert sha256(raw).hexdigest() == NATIVE_SHA256 == anchor['native_receipt_sha256']
    native = json.loads(raw)['regions'][REGION]['spectra']['qso_lrg']

    op = DenseOperator(96)
    norm = native['normalization']
    np.testing.assert_array_equal(op.counts,native['mode_counts'])
    np.testing.assert_allclose(op.k_mean,anchor['output_k'],rtol=1e-12)
    index = int(np.argmin(abs(op.k_mean-BIN)))
    assert abs(op.k_mean[index]-BIN) < 1e-11
    _,qso = bind_inputs(catalogue)
    _,lrg = bind_lrg(catalogue,catalogue/'mock1-lrg-official.json')
    samples = [fft_catalog({role:read_selection(paths['SGC'][role])['low'] for role in ROLES})
               for paths in (qso,lrg)]
    positions = [sample[2] for sample in samples]
    weights = [sample[3] * sample[1].sum()/sample[3].sum() for sample in samples]
    one = phase_sum(op, positions, weights, norm, REPRESENTATIVE)
    np.testing.assert_array_less(peak_relative(np.array(high['single_direction_template']),one),1e-10)
    lattice = np.array(high['mean_template'])
    cache = {}
    comparisons = [average(op, positions, weights, norm, n, r, cache) for n,r in RULES]
    curves = np.array([record['curve'] for record in comparisons])
    nominal = curves[1]
    peaks = np.max(abs(nominal),axis=1)
    gaps = abs(curves - nominal)
    fitted = {
        'bin_index':index,'output_k':float(op.k_mean[index]),'reference_peaks':peaks.tolist(),
        'single':(one[:,index]/peaks).tolist(),'lattice':(lattice[:,index]/peaks).tolist(),
        'rules':(curves[:,:,index]/peaks).tolist(),
        'largest_rule_change_at_bin_per_reference_peak':(gaps[:,:,index].max(axis=0)/peaks).tolist(),
        'all_rules_agree_on_sign_by_channel':np.all(np.sign(curves[:,:,index])==
                                                    np.sign(nominal[:,index]),axis=0).tolist(),
        'change_at_bin_below_distance_from_zero':(gaps[:,:,index].max(axis=0)<abs(nominal[:,index])).tolist(),
        'lattice_curve_peak_relative_difference':peak_relative(nominal,lattice).tolist(),
        'largest_rule_change_across_bins_per_reference_peak':(gaps.max(axis=(0,2))/peaks).tolist(),
    }
    payload = {'scope':'fixed-radius spherical quadrature on the released mock-1 SGC low mask',
               'radius_squared':214,'input_k':float(2*np.pi*RADIUS/BOX),
               'mesh':96,'native_receipt_sha256':NATIVE_SHA256,'lattice_sha256':REFERENCE_DIGEST,
               'source_channels':CHANNELS,'output_k':op.k_mean.tolist(),
               'evaluated_antipodal_directions':len(cache),
               'quadratures':comparisons,'primary':fitted}
    with output.open('x') as stream:
        json.dump(payload,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue',type=Path)
    parser.add_argument('reference',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    main(args.catalogue,args.reference,args.output)
