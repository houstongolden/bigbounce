"""Independently reduce dense wave results and verify the volume weights."""
import argparse
from hashlib import sha256
import json
from math import fsum
from pathlib import Path


def verify(directory, angular_path, midpoint_path, pair_path):
    d = json.loads((directory/'dense-band-result.json').read_text())
    quadrupole = []
    max_error = 0.
    max_angular_sum_error = 0.
    boundaries = []
    for i, checksum in enumerate(d['boundary_hashes']):
        source = (directory/f'dense-band-boundary-{i}.json').read_bytes()
        assert sha256(source).hexdigest() == checksum
        b = json.loads(source)
        weights = b['angular_weights']
        assert abs(fsum(weights)-1) < 2e-15
        expected = [[],[],[]]
        for c in range(3):
            for k in range(9):
                x = fsum(weight*sample[c][k] for weight,sample
                         in zip(weights,b['normalized_values_by_direction'],strict=True))
                max_angular_sum_error = max(max_angular_sum_error,abs(x-b['normalized_curve'][c][k]))
                expected[c].append(x)
        boundaries.append(expected)
    assert max_angular_sum_error < 1e-13
    angular = angular_path.read_bytes()
    radial0 = midpoint_path.read_bytes()
    pair_bytes = pair_path.read_bytes()
    assert sha256(pair_bytes).hexdigest()==d['source_pair_sha256']
    pair = json.loads(pair_bytes)
    assert d['input_bands']==[pair['bands'][i] for i in (9,10)]
    assert d['exact_pair_estimate']==[pair['estimates'][i] for i in (9,10)]
    assert sha256(radial0).hexdigest()==d['point_curve_hashes'][1]
    assert sha256(angular).hexdigest()==d['point_curve_hashes'][2]
    a = json.loads(angular)
    midpoint_curves = [json.loads(radial0)['normalized_reference'],
                       [[value/peak for value in curve] for curve,peak in zip(
                           a['quadratures'][1]['curve'],a['primary']['reference_peaks'],strict=True)]]
    primary = d['primary_output_index']
    for i,((lo,hi),node) in enumerate(zip(d['input_bands'],d['radial_rules'],strict=True)):
        c,h = (hi+lo)/2,(hi-lo)/2
        moment1 = 2*c*h/(3*c*c+h*h)
        moment2 = (c*c/3 + h*h/5)/(c*c+h*h/3)
        weights3 = [(moment2-moment1)/2, 1-moment2, (moment2+moment1)/2]
        weights2 = [(1-moment1)/2,(1+moment1)/2]
        assert max(abs(x-y) for x,y in zip(weights3,node['three_node_weights'],strict=True)) < 1e-14
        assert max(abs(x-y) for x,y in zip(weights2,node['two_node_weights'],strict=True)) < 1e-14
        for n in range(3):
            for k in range(9):
                x,y = boundaries[i][n][k],boundaries[i+1][n][k]
                mid = midpoint_curves[i][n][k]
                full = fsum(w*v for w,v in zip(weights3,[x,mid,y],strict=True))
                linear = fsum(w*v for w,v in zip(weights2,[x,y],strict=True))
                max_error = max(max_error,abs(full-d['normalized_forward_three_node'][i][n][k]),
                                abs(linear-d['normalized_forward_two_node'][i][n][k]))
                if n and k==primary:
                    ref = d['exact_pair_estimate'][i][n][k]
                    quadrupole.append({'input_band':i,'channel_index':n,'forward':full,
                                       'direct_pair':ref,'residual':full-ref,
                                       'endpoint_only':linear,'same_sign':full*ref>0})
    assert max_error < 1e-13
    signed = all(item['same_sign'] and abs(item['residual']) < .025 for item in quadrupole)
    assert signed == (d['primary_signs_match'] and d['primary_within_0025_peak_tolerance'])
    return {'primary':quadrupole,'max_angular_reduction_error':max_angular_sum_error,
            'max_band_disagreement_with_archived_arithmetic':max_error,'primary_crosscheck_holds':signed}


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('directory',type=Path)
    cli.add_argument('--angular',type=Path)
    cli.add_argument('--midpoint',type=Path)
    cli.add_argument('--pair',type=Path)
    cli.add_argument('--output',type=Path)
    cli.add_argument('--require-crosscheck',action='store_true')
    args = cli.parse_args()
    directory = args.directory.resolve()
    result = verify(directory,args.angular or directory.parent/'desi-angular-continuum/angular96.json',
                    args.midpoint or directory/'radial-reference-1.json',
                    args.pair or directory/'band-profile.json')
    if args.require_crosscheck and not result['primary_crosscheck_holds']:
        raise SystemExit('The registered sign and tolerance cross-check did not hold.')
    rendered = json.dumps(result,indent=2,allow_nan=False)+'\n'
    if args.output:
        with args.output.open('x') as output:
            output.write(rendered)
    else:
        print(rendered,end='')
