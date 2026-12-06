"""Verify batch sums and Fieller limits with common-pair covariance."""
import argparse
import json
from math import sqrt
from pathlib import Path
from statistics import covariance, mean, stdev

from scipy.stats import t


def limits(a,b,sa,sb,cov,critical):
    c2=critical**2
    leading=b*b-c2*sb*sb
    middle=2*(a*b-c2*cov)
    constant=a*a-c2*sa*sa
    disc=middle**2-4*leading*constant
    if leading<=0 or disc<0:
        return None
    return [(-middle-sqrt(disc))/(2*leading),(-middle+sqrt(disc))/(2*leading)]


def verify(path):
    data=json.loads(path.read_text())
    batches=data['shared_component_batches']
    n=len(batches)
    assert n==32 and data['out_indices']==[3,4,5]
    t_abs=float(t.isf(.05/96,n-1))
    t_delta=float(t.isf(.05/72,n-1))
    t_ratio=float(t.isf(.05/16,n-1))
    observed={}
    columns=[]
    absolute_count,delta_count=0,0
    largest_delta=0.
    for block in ('absolute','paired'):
        given=data[block]
        m=t_abs if block=='absolute' else t_delta
        assert abs(given['multiplier']-m)<1e-12
        for b in range(2):
            for x in range(2):
                for g in range(4 if block=='absolute' else 3):
                    for o in range(3):
                        if block=='absolute':
                            cells=[sum(batch[b][x][k][o] for k in range(g+1)) for batch in batches]
                            columns.append(cells)
                            observed[b,x,g,o]=cells
                        else:
                            cells=[batch[b][x][g+1][o] for batch in batches]
                        avg=mean(cells)
                        se=stdev(cells)/sqrt(n)
                        low,high=avg-m*se,avg+m*se
                        low2,high2=given['simultaneous_95_intervals'][b][x][g][o]
                        assert abs(given['means'][b][x][g][o]-avg)<1e-13
                        assert max(abs(low-low2),abs(high-high2))<1e-13
                        if block=='absolute':
                            absolute_count+=low>0 or high<0
                        else:
                            delta_count+=low>0 or high<0
                            largest_delta=max(largest_delta,abs(avg))
    errors=max(abs(covariance(a,b)/n-x) for a,row in zip(columns,data['absolute_mean_covariance'],strict=True)
               for b,x in zip(columns,row,strict=True))
    assert errors<1e-13
    primary=[]
    p=1
    for band in range(2):
        for g,geometry in enumerate(data['output_geometry']):
            aa=observed[band,0,g,p]
            bb=observed[band,1,g,p]
            a,b=mean(aa),mean(bb)
            sa,sb=stdev(aa)/sqrt(n),stdev(bb)/sqrt(n)
            cov=covariance(aa,bb)/n
            root=limits(a,b,sa,sb,cov,t_ratio)
            primary.append({'band':band,'geometry':g,'name':geometry,
                           'monopole_input':a,'quadrupole_input':b,'pair_mc_correlation':cov/(sa*sb),
                           'ratio':-a/b if root else None,'ratio_joint_95':root,
                           'monopole_interval':[a-t_abs*sa,a+t_abs*sa],
                           'quadrupole_interval':[b-t_abs*sb,b+t_abs*sb]})
    return {'resolved_absolute_coefficients':absolute_count,'resolved_consecutive_differences':delta_count,
            'max_abs_paired_difference':largest_delta,'max_covariance_recompute_error':errors,
            'joint_ratio_multiplier':t_ratio,'registered':primary}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('result',type=Path)
    p.add_argument('--output',type=Path)
    p.add_argument('--require-registered-signs',action='store_true')
    a=p.parse_args()
    result=verify(a.result)
    cells=result['registered']
    if a.require_registered_signs:
        assert len(cells)==8
        assert all(row['ratio_joint_95'] is not None and row['quadrupole_interval'][0] > 0
                   and (row['monopole_interval'][0] > 0 if row['band']==0 else row['monopole_interval'][1] < 0)
                   for row in cells)
    packet=json.dumps(result,indent=2,allow_nan=False)+'\n'
    if a.output:
        with a.output.open('x') as stream:
            stream.write(packet)
    else:
        print(packet,end='')
