"""Independently reduce band and broadband mock-window predictions."""
import argparse
from hashlib import sha256
import json
from math import fsum,sqrt
from pathlib import Path
from statistics import mean,stdev

from scipy.stats import t


def verify(path,template_path):
    record=json.loads(path.read_text())
    model_bytes=template_path.read_bytes()
    assert sha256(model_bytes).hexdigest()==record['template_sha256']
    model=json.loads(model_bytes)
    assert model['relative_coefficients']==record['relative_kaiser_coefficients']
    response=record['shared_response_batches']
    n=len(response)
    assert n==32 and record['out_indices']==[3,4,5]
    multipoles=record['relative_kaiser_coefficients']
    mass=record['input_mass_k2_pm'][:9]
    assert len(mass)==9 and min(mass)>0
    weights=[m/fsum(mass) for m in mass]
    assert max(abs(x-y) for x,y in zip(weights,record['broad_mass_fractions'],strict=True))<1e-14
    comparisons=[]
    broad=[]
    signs=0
    for g in range(2):
        for o in range(3):
            linear=[]
            for b in range(11):
                raw=[tuple(x*y for x,y in zip((batch[b][l][g][o] for l in range(3)),multipoles,strict=True))
                     for batch in response]
                series=[fsum(item) for item in raw]
                values=[mean(item) for item in zip(*raw,strict=True)]
                if b<9:
                    linear.append(raw)
                avg=mean(series)
                se=stdev(series)/sqrt(n)
                mult=float(t.isf(.05/132,n-1))
                lo,hi=avg-mult*se,avg+mult*se
                expected=record['kaiser_band_responses']
                assert abs(expected['means'][b][g][o]-avg)<1e-13
                actual=expected['joint_95_intervals'][b][g][o]
                assert max(abs(lo-actual[0]),abs(hi-actual[1]))<1e-13
                signs+=lo>0 or hi<0
                if b>=9 and o==1:
                    k=float(t.isf(.05/8,n-1))
                    lo,hi=avg-k*se,avg+k*se
                    known=record['registered_narrow_band']['joint_95_intervals'][b-9][g]
                    assert max(abs(lo-known[0]),abs(hi-known[1]))<1e-13
                    comparisons.append({'band':b,'geometry':g,'contributions':values,
                                        'total':avg,'simultaneous_95_interval':[lo,hi],
                                        'monopole_only':values[0]})
            combined=[tuple(fsum(w*row[l] for w,row in zip(weights,items,strict=True))
                            for l in range(3)) for items in zip(*linear,strict=True)]
            direct=[fsum(item) for item in combined]
            ext=[mean(row) for row in zip(*combined,strict=True)]
            avg=mean(direct)
            se=stdev(direct)/sqrt(n)
            k=float(t.isf(.05/12,n-1))
            lo,hi=avg-k*se,avg+k*se
            old=record['kaiser_broadband']['joint_95_intervals'][g][o]
            assert max(abs(lo-old[0]),abs(hi-old[1]))<1e-13
            broad.append({'geometry':g,'out_local_index':o,'output_k':record['output_k'][o],
                          'contributions':ext,'total':avg,'simultaneous_95_interval':[lo,hi]})
    return {'registered_narrow':comparisons,'broadband':broad,'resolved_11_band_cells':signs,
            'max_abs_narrow_hexadecapole_contribution':max(abs(row['contributions'][2]) for row in comparisons)}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('result',type=Path)
    p.add_argument('template',type=Path)
    a=p.parse_args()
    print(json.dumps(verify(a.result,a.template),indent=2,allow_nan=False))
