"""Deterministic endpoint Legendre point controls from full-catalogue repaints."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import time

import numpy as np

from angular_average import rule
from dense_wave import DenseOperator
from direct_pairs import CHANNELS
from radial_baseline import RADII, setup

POINT_IDS = (1,2)


def unit(positions):
    norms = np.linalg.norm(positions, axis=1)
    assert np.all(norms > 0)
    return positions/norms[:,None]


def legendre(mu):
    return (3*mu**2-1)/2


def directional_responses(operator, positions, weights, sight, normalization, k, direction):
    phases = [x @ (k*direction) for x in positions]
    modulation = [legendre(n @ direction) for n in sight]
    response = 0
    for trig in (np.cos,np.sin):
        base = [w*trig(theta) for w,theta in zip(weights,phases,strict=True)]
        ordinary = [operator.fields(x,w,(0,0,0)) for x,w in zip(positions,base,strict=True)]
        weighted = [operator.fields(x,w*p,(0,0,0)) for x,w,p in zip(positions,base,modulation,strict=True)]
        cases = [(weighted[0],ordinary[1]),(ordinary[0],weighted[1])]
        rows = []
        for (a0,a2),(b0,b2) in cases:
            rows.append([operator.shell(term*operator.compensation)/normalization
                         for term in (a0*b0.conj(),a2*b0.conj(),b2*a0.conj())])
        response = response+np.array(rows)
    return response


def main(catalogue, angular, index, output):
    start = time.monotonic()
    anchor,native,positions,weights,peaks = setup(catalogue,angular)
    k = RADII[index]
    sight = [unit(pos) for pos in positions]
    op = DenseOperator(96)
    np.testing.assert_array_equal(op.counts,native['mode_counts'])
    np.testing.assert_allclose(op.k_mean,anchor['output_k'],rtol=1e-12)
    directions,node_weights = rule(17,False)
    values = []
    for i,direction in enumerate(directions,start=1):
        values.append(directional_responses(op,positions,weights,sight,native['normalization'],k,direction)
                      /peaks[None,:,None])
        if i%10==0 or i==len(directions):
            print(f'Input P2 center {index}: {i}/{len(directions)} full-mask directions',flush=True)
    means = np.einsum('n,necb->ecb',node_weights,values)
    payload = {'input_k':float(k),'old_radius_index':index,'mesh':96,'channels':CHANNELS,
               'input_endpoint_order':['QSO','LRG'],'angular_order':17,
               'output_k':anchor['output_k'],'source_angular_sha256':sha256(angular.read_bytes()).hexdigest(),
               'source_native_sha256':anchor['native_receipt_sha256'],'fixed_reference_peaks':peaks.tolist(),
               'angular_directions':directions.tolist(),'angular_weights':node_weights.tolist(),
               'direction_responses':np.array(values).tolist(),'endpoint_normalized_curve':means.tolist(),
               'wall_seconds_inside_process':time.monotonic()-start}
    with output.open('x') as stream:
        json.dump(payload,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('catalogue',type=Path)
    p.add_argument('angular',type=Path)
    p.add_argument('index',type=int,choices=POINT_IDS)
    p.add_argument('output',type=Path)
    a = p.parse_args()
    main(a.catalogue,a.angular,a.index,a.output)
