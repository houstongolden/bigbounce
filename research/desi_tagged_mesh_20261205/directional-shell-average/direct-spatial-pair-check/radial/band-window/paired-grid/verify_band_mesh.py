"""Independently verify and summarize the paired-grid finite-band batches."""
import argparse
import json
from math import sqrt
from pathlib import Path
from statistics import covariance, mean, stdev

from scipy.stats import t


def verify(path, earlier_path):
    r = json.loads(path.read_text())
    earlier = json.loads(earlier_path.read_text())
    names = ('coarse', 'fine_minus_coarse', 'fine')
    batches = r['shared_batches']
    n = len(batches)
    assert n == 32
    m24 = t.ppf(1-.05/48,n-1)
    m4 = t.ppf(1-.05/8,n-1)
    columns = []
    results = {}
    for component,name in enumerate(names):
        qualified = 0
        primary = []
        all_quad = []
        for b in range(4):
            for c in range(3):
                for o in range(3):
                    series = [sample[component][b][c][o] for sample in batches]
                    assert all(abs(sample[0][b][c][o]+sample[1][b][c][o]-sample[2][b][c][o]) < 2e-15
                               for sample in batches)
                    columns.append(series)
                    observed, se = mean(series), stdev(series)/sqrt(n)
                    assert abs(r[name]['means'][b][c][o]-observed) < 2e-14
                    assert abs(r[name]['standard_errors'][b][c][o]-se) < 2e-14
                    if c == 0:
                        continue
                    endpoints = r[name]['quadrupole_95_percent_intervals'][b][c-1][o]
                    low,high = observed-m24*se,observed+m24*se
                    assert max(abs(low-endpoints[0]),abs(high-endpoints[1])) < 2e-14
                    sign = 1 if low > 0 else -1 if high < 0 else 0
                    qualified += sign != 0
                    all_quad.append({'input':b,'order':c,'output':o,'value':observed,
                                     'interval':[low,high],'sign':sign,'se':se})
                    if b >= 2 and o == 1:
                        lo,hi = observed-m4*se,observed+m4*se
                        saved = r[name]['primary_95_percent_intervals'][b-2][c-1]
                        assert max(abs(lo-saved[0]),abs(hi-saved[1])) < 2e-14
                        primary.append({'input':b,'order':c,'value':observed,
                                        'interval':[lo,hi],'sign':1 if lo>0 else -1 if hi<0 else 0})
        results[name] = {'resolved':qualified,'primary':primary,'quadrupoles':all_quad}
    matrix = r['joint_mean_covariance']
    assert len(matrix)==108 and all(len(row)==108 for row in matrix)
    error = max(abs(covariance(a,b)/n-observed) for a,row in zip(columns,matrix,strict=True)
                for b,observed in zip(columns,row,strict=True))
    assert error < 2e-14
    scores = []
    rediscovered_signs = 0
    for row in results['coarse']['quadrupoles']:
        b,c,o = row['input'],row['order'],row['output']
        bi,oi = r['band_indices'][b],r['out_indices'][o]
        old = earlier['estimates'][bi][c][oi]
        old_se = earlier['standard_errors'][bi][c][oi]
        scores.append(abs(old-row['value'])/sqrt(old_se**2+row['se']**2))
    signs_96 = [item['sign'] for item in results['coarse']['quadrupoles']]
    signs_128 = [item['sign'] for item in results['fine']['quadrupoles']]
    rediscovered_signs = sum(a==b and a!=0 for a,b in zip(signs_96,signs_128,strict=True))
    opposed_signs = sum(a*b==-1 for a,b in zip(signs_96,signs_128,strict=True))
    return {'results':results,'same_resolved_sign_on_both_meshes':rediscovered_signs,
            'opposite_resolved_sign_on_both_meshes':opposed_signs,
            'max_combined_mc_se_vs_independent_coarse':max(scores),
            'covariance_max_absolute_recompute_delta':error,
            'joint_covariance_rank_upper_bound':n-1}


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('result',type=Path)
    p.add_argument('earlier',type=Path)
    args = p.parse_args()
    print(json.dumps(verify(args.result,args.earlier),indent=2,allow_nan=False))
