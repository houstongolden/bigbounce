"""Recompute shared-pair sight-line contrasts and cancellation thresholds."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import covariance, mean, stdev
from math import sqrt

from scipy.stats import t
from verify_input_p2 import ratio


def verify(result, p0, earlier):
    data=json.loads(result.read_text())
    p0_source=p0.read_bytes()
    earlier_source=earlier.read_bytes()
    assert sha256(p0_source).hexdigest()==data['prior_monopole_sha256']
    assert sha256(earlier_source).hexdigest()==data['prior_input_p2_sha256']
    baseline=json.loads(p0_source)
    old=json.loads(earlier_source)
    draws=data['shared_component_batches']
    n=len(draws)
    assert n==32
    t_common=float(t.isf(.05/216,n-1))
    t_ratio=float(t.isf(.05/24,n-1))
    columns=[]
    n_absolute,n_paired=0,0
    max_abs_difference=0.
    max_endpoint_check=0.
    registered=[]
    contrast_primary=[]
    for i,b in enumerate(data['input_band_ids']):
        for c in range(3):
            for j in range(3):
                for o in range(9):
                    a=[item[i][0][j][o] for item in draws]
                    m=[item[i][1][j][o] for item in draws]
                    v=[item[i][2][j][o] for item in draws]
                    vals=((a,m),([x+y for x,y in zip(a,m,strict=True)],v),
                          ([x+y for x,y in zip(a,v,strict=True)],[x-y for x,y in zip(m,v,strict=True)]))[c]
                    columns.append(vals[0])
                    for target,series in zip(('absolute','paired'),vals,strict=True):
                        average,error=mean(series),stdev(series)/sqrt(n)
                        block=data[target]
                        assert abs(average-block['all_channel_means'][i][c][j][o]) < 1e-13
                        assert abs(error-block['all_channel_standard_errors'][i][c][j][o]) < 1e-13
                        if j==0:
                            continue
                        lo,hi=average-t_common*error,average+t_common*error
                        low,high=block['joint_quadrupole_intervals'][i][c][j-1][o]
                        assert max(abs(lo-low),abs(hi-high)) < 1e-13
                        if target=='paired':
                            n_paired+=lo>0 or hi<0
                            max_abs_difference=max(max_abs_difference,abs(average))
                            if o==data['primary_output_index']:
                                contrast_primary.append({'band':i,'contrast':c,'order':j,
                                                         'difference':average,'interval':[lo,hi]})
                            continue
                        n_absolute+=lo>0 or hi<0
                        if c==0:
                            old_se=old['symmetric_mc_standard_errors'][i][j][o]
                            old_value=old['symmetric_normalized_means'][i][j][o]
                            max_endpoint_check=max(max_endpoint_check,abs(average-old_value)/sqrt(error**2+old_se**2))
                        if o!=data['primary_output_index']:
                            continue
                        mono=baseline['estimates'][b][j][o]
                        mono_error=baseline['standard_errors'][b][j][o]
                        ratio_limits=ratio(mono,average,mono_error,error,t_ratio)
                        registered.append({'band':i,'convention':c,'order':j,'quadrupole_input':average,
                                           'quadrupole_input_interval':[lo,hi],
                                           'root':-mono/average if ratio_limits else None,
                                           'root_joint_interval':ratio_limits})
    matrix=data['absolute_mean_covariance']
    error=max(abs(covariance(a,b)/n-v) for a,row in zip(columns,matrix,strict=True)
              for b,v in zip(columns,row,strict=True))
    assert error < 1e-13
    return {'absolute_quad_signs_resolved':n_absolute,'paired_quad_changes_resolved':n_paired,
            'largest_abs_paired_change':max_abs_difference,
            'max_combined_mc_error_units_vs_old_symmetric':max_endpoint_check,
            'max_covariance_difference':error,'registered':registered,'registered_differences':contrast_primary}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('result','p0','earlier'):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    print(json.dumps(verify(a.result,a.p0,a.earlier),indent=2,allow_nan=False))
