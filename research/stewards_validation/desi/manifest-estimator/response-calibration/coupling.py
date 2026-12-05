"""Compare all finite couplings of the same published calibration marginal."""
import argparse
import hashlib
import io
import json
import tarfile
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
FILES = {'1.9':'zenodo/fig_4_prior_z1.9.txt','2.1':'zenodo/fig_4_prior_z_2.1.txt'}


def maximum_pairs(left, right, compatible):
    # Ascending order; match each feasible right value to the smallest remaining left.
    lhs = np.sort(left)
    used = 0
    for rhs in np.sort(right):
        if used < len(lhs) and compatible(lhs[used], rhs):
            used += 1
    return used


def evaluate(path):
    archive = Path(path).read_bytes()
    assert hashlib.md5(archive).hexdigest() == 'aa52f7be83b532c68ca49cbd11a80e5f'
    fits = json.loads((HERE/'results.json').read_bytes())['cases']
    result = {'protocol':'e4cc5b13','zenodo_record':18469267,
              'archive_sha256':hashlib.sha256(archive).hexdigest(),'samples':{}}
    with tarfile.open(fileobj=io.BytesIO(archive),mode='r:*') as tar:
        for z,name in FILES.items():
            member = tar.extractfile(name).read()
            p = np.loadtxt(io.BytesIO(member))
            assert p.ndim==1 and np.all(np.isfinite(p)) and np.max(p)<=1.6+1e-7
            n=len(p)
            cases={}
            for key,fit in fits.items():
                bl,bh=fit['b']
                assert p.max()<min(bl,bh)
                low=fit['u'][0]/(bl-p)
                high=fit['u'][1]/(bh-p)
                delta = high[None,:]-low[:,None]
                score=(delta>0).astype(int)
                min_idx=linear_sum_assignment(score)
                max_idx=linear_sum_assignment(score,maximize=True)
                least,most=[int(score[idx].sum()) for idx in (min_idx,max_idx)]
                assert most == maximum_pairs(low,high,np.less)
                assert least == n-maximum_pairs(high,low,np.less_equal)
                cases[key]=dict(n=n,min_positive_pairs=least,max_positive_pairs=most,
                     same_positive_pairs=int(np.trace(score)),independent_positive_pairs=int(score.sum()),
                     independent_pairs=n*n,tied_pairs=int((delta==0).sum()),
                     min_fraction=least/n,max_fraction=most/n,
                     independent_fraction=float(score.mean()),same_fraction=float(np.trace(score)/n))
            result['samples'][z]=dict(n=n,mean=float(p.mean()),minimum=float(p.min()),maximum=float(p.max()),
                 member_sha256=hashlib.sha256(member).hexdigest(),cases=cases)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('archive',type=Path)
    result=evaluate(parser.parse_args().archive)
    (HERE/'coupling-results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    for z, sample in result['samples'].items():
        print(z,sample['n'],sample['mean'],sample['minimum'],sample['maximum'])
        for k, c in sample['cases'].items():
            print(k,[(v,round(c[v],4)) for v in ['same_fraction','independent_fraction','min_fraction','max_fraction']])
