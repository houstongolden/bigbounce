"""Validate finite-band pair responses with full-catalogue field paints."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import time

import numpy as np
from numpy.polynomial import Polynomial

from angular_average import rule
from dense_wave import BOX, DenseOperator
from radial_baseline import RADII, setup
from radial_profile import read_references
from shell_average import phase_sum

PAIR_HASH = '2f9e8dca051bd2be3117c1a1ad1af29ed59d4823b3d68e0324b85a302cf276cf'
REF_HASHES = (
    'ecffb1ab75793f7eade4f05216ab9491d7a4bf81f9ddecca05836d9ec0e6f930',
    '10aea50202d63e77bc72323d6aabf678a3405b52e57f46fe3dff8b045bb6a98e',
    'b837743216954eb33553cd585f778c95bf64bd83bba82fa7e9990aa7e02d9d02',
    'c64a1f7ada2c5ae0005b3e5139dae066253f21e17d4d65a50f94d8ade420c2bb',
)
BAND_IDS = (9, 10)
NODES = ([-1., 0., 1.], [-1., 1.])


def read_pair(directory):
    data = (directory/'band-profile.json').read_bytes()
    assert sha256(data).hexdigest() == PAIR_HASH
    prior = json.loads(data)
    bands = np.array(prior['bands'])[list(BAND_IDS)]
    np.testing.assert_allclose(bands.mean(axis=1), RADII[1:3], rtol=0, atol=2e-17)
    assert bands[0,1] == bands[1,0] and prior['primary']['bin_index'] == 4
    return prior, bands


def paint_boundary(catalogue, anchor_path, directory, index, output):
    before = time.monotonic()
    prior, bands = read_pair(directory)
    anchor, native, positions, weights, peaks = setup(catalogue, anchor_path)
    edges = (bands[0,0], bands[0,1], bands[1,1])
    assert 0 <= index < len(edges)
    k = edges[index]
    dense = DenseOperator(96)
    np.testing.assert_array_equal(dense.counts, native['mode_counts'])
    np.testing.assert_allclose(dense.k_mean, prior['output_k'], rtol=1e-12)
    directions, coefficients = rule(17, False)
    values = []
    for i, node in enumerate(directions, start=1):
        values.append(phase_sum(dense, positions, weights, native['normalization'],
                                node * (k*BOX/(2*np.pi))) / peaks[:,None])
        if i % 10 == 0 or i == len(directions):
            print(f'Boundary {index}: {i}/{len(directions)} antipodal directions', flush=True)
    curve = np.einsum('j,jcb->cb', coefficients, values)
    with output.open('x') as stream:
        json.dump({'index':index,'input_k':float(k),'angular_order':17,'rotated':False,
                   'angular_weights':coefficients.tolist(),'directions':directions.tolist(),
                   'normalized_values_by_direction':np.array(values).tolist(),
                   'normalized_curve':curve.tolist(),'output_k':prior['output_k'],
                   'native_receipt_sha256':anchor['native_receipt_sha256'],
                   'pair_result_sha256':PAIR_HASH,'wall_seconds_inside_process':time.monotonic()-before},
                  stream, indent=2, allow_nan=False)
        stream.write('\n')


def weights_for_band(lo, hi, nodes):
    center, half = (hi+lo)/2, (hi-lo)/2
    volume_weight = Polynomial([center, half])**2
    normalization = volume_weight.integ()(1)-volume_weight.integ()(-1)
    table = []
    for selected in nodes:
        basis = Polynomial([1])
        for other in nodes:
            if other != selected:
                basis *= Polynomial([-other,1])/(selected-other)
        integrated = (volume_weight*basis).integ()
        table.append(float((integrated(1)-integrated(-1))/normalization))
    assert min(table) > 0
    errors = []
    for power in range(len(nodes)):
        polynomial = volume_weight*Polynomial([0,1])**power
        integral = polynomial.integ()
        expect = (integral(1)-integral(-1))/normalization
        errors.append(float(abs(np.dot(table, np.array(nodes)**power)-expect)))
    assert max(errors) < 1e-14
    return table, max(errors)


def assemble(catalogue, anchor_path, directory, output):
    prior, bands = read_pair(directory)
    anchor, _, _, _, peaks = setup(catalogue, anchor_path)
    refs, hashes = read_references(anchor, peaks, directory)
    assert tuple(hashes) == REF_HASHES
    boundary = []
    boundary_hashes = []
    edges = [bands[0,0], bands[0,1], bands[1,1]]
    for index, edge in enumerate(edges):
        raw = (directory/f'dense-band-boundary-{index}.json').read_bytes()
        endpoint = json.loads(raw)
        boundary_hashes.append(sha256(raw).hexdigest())
        assert (endpoint['index']==index and endpoint['input_k']==edge and endpoint['angular_order']==17
                and not endpoint['rotated'] and endpoint['pair_result_sha256']==PAIR_HASH
                and endpoint['native_receipt_sha256']==anchor['native_receipt_sha256']
                and endpoint['output_k']==prior['output_k'])
        points = np.array(endpoint['normalized_values_by_direction'])
        measured = np.einsum('j,jcb->cb', endpoint['angular_weights'], points)
        np.testing.assert_allclose(measured,endpoint['normalized_curve'],rtol=1e-14,atol=1e-15)
        boundary.append(measured)
    forward,linear,rules = [],[],[]
    for i,(lo,hi) in enumerate(bands):
        w3,e3 = weights_for_band(lo,hi,NODES[0])
        w2,e2 = weights_for_band(lo,hi,NODES[1])
        forward.append(np.einsum('j,jcb->cb', w3, [boundary[i], refs[i+1], boundary[i+1]]))
        linear.append(np.einsum('j,jcb->cb', w2, [boundary[i], boundary[i+1]]))
        rules.append({'three_node_weights':w3,'two_node_weights':w2,
                      'max_moment_errors':[e3,e2]})
    exact_pair = np.array(prior['estimates'])[list(BAND_IDS)]
    forward,linear = np.array(forward),np.array(linear)
    residual = forward-exact_pair
    primary = prior['primary']['bin_index']
    dense_sign = np.sign(forward[:,1:,primary])
    pair_sign = np.sign(exact_pair[:,1:,primary])
    primary_delta = residual[:,1:,primary]
    record = {'scope':'deterministic forward repaint using finite angular and radial quadrature at 96³',
              'input_bands':bands.tolist(),'output_k':prior['output_k'],'primary_output_index':primary,
              'source_pair_sha256':PAIR_HASH,'point_curve_hashes':hashes,
              'boundary_hashes':boundary_hashes,'radial_rules':rules,'angular_order':17,
              'normalized_forward_three_node':forward.tolist(),
              'normalized_forward_two_node':linear.tolist(),'exact_pair_estimate':exact_pair.tolist(),
              'forward_minus_pair':residual.tolist(),
              'primary_max_abs_delta':float(np.max(abs(primary_delta))),
              'primary_signs_match':bool(np.all(dense_sign==pair_sign)),
              'primary_within_0025_peak_tolerance':bool(np.max(abs(primary_delta)) < .025),
              'max_quad_abs_delta':float(np.max(abs(residual[:,1:]))),
              'max_quad_three_minus_two_abs':float(np.max(abs(forward[:,1:]-linear[:,1:]))),
              'primary_quad_three_minus_two':(forward[:,1:,primary]-linear[:,1:,primary]).tolist()}
    with output.open('x') as stream:
        json.dump(record,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue',type=Path)
    parser.add_argument('angular',type=Path)
    parser.add_argument('directory',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--boundary',type=int)
    a = parser.parse_args()
    if a.boundary is None:
        assemble(a.catalogue,a.angular,a.directory,a.output)
    else:
        paint_boundary(a.catalogue,a.angular,a.directory,a.boundary,a.output)
