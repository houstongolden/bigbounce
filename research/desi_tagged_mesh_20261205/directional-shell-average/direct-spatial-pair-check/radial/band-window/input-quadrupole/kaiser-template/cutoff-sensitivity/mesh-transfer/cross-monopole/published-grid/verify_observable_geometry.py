"""Verify sparse-estimator mode selections and re-reduce all paired results."""
from hashlib import sha256
from itertools import product
import json
from math import fsum, isclose, pi, sqrt
from pathlib import Path
from statistics import mean, stdev
import sys

from scipy.stats import t


def close(a,b):
    assert isclose(a,b,rel_tol=3e-12,abs_tol=3e-13),(a,b)


def reduction(values, saved, shape, critical):
    avg=mean(values)
    margin=critical*stdev(values)/sqrt(len(values))
    interval=[avg-margin,avg+margin]
    expected=saved['means'][shape[0]][shape[1]]
    bounds=saved['joint_95_intervals'][shape[0]][shape[1]]
    close(avg,expected)
    close(interval[0],bounds[0])
    close(interval[1],bounds[1])
    return {'mean':avg,'interval':interval}


def verify(output, baseline):
    observed=json.loads(output.read_text())
    prior=baseline.read_bytes()
    original=json.loads(prior)
    assert sha256(prior).hexdigest()==observed['source_monopole_sha256']
    assert observed['template_sha256']==original['template_sha256']
    assert observed['seed']==original['seed'] and observed['validation_pairs']==original['validation_pairs']
    assert observed['new_geometry']['box']==6000 and observed['new_geometry']['mesh']==1000
    assert observed['fft_oracle_max_absolute_error']<5e-13
    raw=observed['paired_batches']
    assert len(raw)==len(original['absolute_batches'])==32
    critical=float(t.isf(.05/12,len(raw)-1))
    rows=[]
    spacing=2*pi/observed['new_geometry']['box']
    for o,(lo,hi) in enumerate(observed['output_edges']):
        assert observed['checks'][o]['prior_geometry_max_absolute_error']<5e-13
        assert observed['checks'][o]['paired_bridge_max_absolute_error']<1e-12
        # Fully enumerate the integer lattice with both signs for the oracle.
        modes=[spacing*sqrt(x*x+y*y+z*z) for x,y,z in product(range(-15,16),repeat=3)]
        occupied=[k for k in modes if lo<=k<hi]
        assert len(occupied)==observed['mode_counts'][o]
        close(mean(occupied),observed['new_output_k'][o])
        for i,cutoff in enumerate((.020,.080)):
            original_leakage,changes=[],[]
            for batch,old in zip(raw,original['absolute_batches'],strict=True):
                p=fsum(old[0][i][ell][o] for ell in (1,2))
                close(batch[0][i][o],p)
                original_leakage.append(p)
                changes.append(batch[1][i][o])
            full=[p+delta for p,delta in zip(original_leakage,changes,strict=True)]
            rows.append({'edges':[lo,hi],'old_k':observed['original_output_k'][o],
                         'new_k':mean(occupied),'mode_count':len(occupied),'cutoff':cutoff,
                         'old_mean':mean(original_leakage),
                         'old_interval':original['leakage']['joint_95_intervals'][0][i][o],
                         'new':reduction(full,observed['absolute_leakage'],(i,o),critical),
                         'paired_change':reduction(changes,observed['geometry_change'],(i,o),critical)})
    return {'rows':rows,'dense_oracle_max_error':observed['fft_oracle_max_absolute_error']}


if __name__=='__main__':
    print(json.dumps(verify(*map(Path,sys.argv[1:])),indent=2,allow_nan=False))
