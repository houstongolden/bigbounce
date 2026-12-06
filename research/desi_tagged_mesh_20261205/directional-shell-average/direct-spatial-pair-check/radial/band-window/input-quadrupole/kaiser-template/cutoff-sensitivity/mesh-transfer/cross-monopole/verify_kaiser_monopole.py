"""Rebuild cross-monopole component sums and simultaneous intervals."""

from hashlib import sha256
import json
from math import fsum, isclose, sqrt
from pathlib import Path
from statistics import mean, stdev
import sys

from scipy.stats import t


def close(a,b):
    assert isclose(a,b,abs_tol=3e-13,rel_tol=1e-13),(a,b)


def check(series,stored,keys,family):
    avg=mean(series)
    margin=float(t.isf(.05/(2*family),len(series)-1))*stdev(series)/sqrt(len(series))
    actual_mean,actual_interval=stored['means'],stored['joint_95_intervals']
    for key in keys:
        actual_mean,actual_interval=actual_mean[key],actual_interval[key]
    close(actual_mean,avg)
    for got,expected in zip(actual_interval,[avg-margin,avg+margin],strict=True):
        close(got,expected)
    return {'mean':avg,'interval':[avg-margin,avg+margin]}


def verify(run,model):
    data=json.loads(run.read_text())
    assert data['template_sha256']==sha256(model.read_bytes()).hexdigest()
    assert data['mesh_sizes']==[96,256] and data['batch_count']==32 and len(data['lookup_checks'])==6
    assert max(value for _,_,errors in data['lookup_checks'] for value in errors)<1e-12
    raw=data['coarse_and_mesh_delta_batches']
    absolute=data['absolute_batches']
    assert len(raw)==len(absolute)==32
    rows=[]
    for i,tag in enumerate(data['input_constructions']):
        for o,k in enumerate(data['output_k']):
            differences=[fsum(item[1][i][ell][o] for ell in (1,2)) for item in raw]
            contrast=check(differences,data['paired_leakage_change'],[i,o],12)
            for m,mesh in enumerate(data['mesh_sizes']):
                components = []
                for batch,compiled in zip(raw,absolute,strict=True):
                    recovered=[fsum(batch[j][i][ell][o] for j in range(m+1)) for ell in range(3)]
                    for ell,val in enumerate(recovered):
                        close(val,compiled[m][i][ell][o])
                    components.append(recovered)
                monopole=check([x[0] for x in components],data['monopole_input_only'],[m,i,o],24)
                total=check([fsum(x) for x in components],data['full'],[m,i,o],24)
                leakage=check([fsum(x[1:]) for x in components],data['leakage'],[m,i,o],24)
                lo,hi=monopole['interval']
                ratio=100*leakage['mean']/monopole['mean'] if lo>0 or hi<0 else None
                rows.append({'mesh':mesh,'input':tag,'output_k':k,'monopole':monopole,
                             'full':total,'leakage':leakage,'paired_mesh_change':contrast,
                             'input_p2':mean(x[1] for x in components),'input_p4':mean(x[2] for x in components),
                             'relative_leakage_percent':ratio})
    return {'rows':rows}


if __name__=='__main__':
    print(json.dumps(verify(*map(Path,sys.argv[1:])),indent=2,allow_nan=False))
