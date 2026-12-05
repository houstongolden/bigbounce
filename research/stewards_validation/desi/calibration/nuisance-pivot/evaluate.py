"""Invert linear restrictions on the five regional PNG response coefficients."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import f as fisher

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from nonlinear_coverage import P, templates, value

GRID = np.arange(-1500, 1501, 10)
TRUTHS = [(2.3,2.6,0,0), (2.3,2.6,-50,50), (1.6,2.6,-50,50)]


def restrictions(x):
    # Coefficient order [b², bv, v², b, v], v = (f/100)(b-p).
    rows = np.array([[0.,0.,0.,-x,1.],[-x,1.,0.,P*x,0.],[0.,-x,1.,0.,P*x]])
    return rows, np.array([x*P,0.,0.])


def project(inverse, reg, amplitude):
    rows,offset = restrictions(amplitude/100)
    d = rows @ inverse[reg*5:reg*5+5]
    u,s,vh = np.linalg.svd(d,full_matrices=False)
    # Orthonormalize the known contrasts before estimating their covariance.
    assert s[-1] > s[0]*1e-12
    return vh, (u.T@offset)/s


def statistic(data, cov, projection):
    h, offset = projection
    residual = data@h.T + offset
    reduced = (h@cov)@h.T
    answer = np.linalg.solve(reduced,residual[...,None])[...,0]
    return np.sum(residual*answer,axis=-1)


def train_cov(rng,n,count):
    result=np.empty((count,10,10))
    for start in range(0,count,32):
        batch=rng.normal(size=(min(32,count-start),n,10))
        batch-=batch.mean(axis=1,keepdims=True)
        result[start:start+len(batch)]=(batch.transpose(0,2,1)@batch)/(n-1)
    return result


def run():
    matrix, hashes, operator_hash = templates()
    offset = matrix[:,5]+matrix[:,11]
    keep = [0,1,2,3,4,6,7,8,9,10]
    scale = np.tile([1,100,10000,1,100],2)
    columns = matrix[:,keep]*scale
    inverse = np.linalg.solve(columns,np.eye(10))
    np.testing.assert_allclose(inverse@columns,np.eye(10),rtol=0,atol=1e-8)
    projections = [[project(inverse,r,f) for f in GRID] for r in range(2)]
    rng = np.random.default_rng(654083)
    report = []
    for n in [16,401]:
        nu = n-1
        cutoff = 3*nu/(nu-2)*fisher.ppf(.975,3,nu-2)
        for blow,bhigh,flow,fhigh in TRUTHS:
            center=value(matrix,[blow,flow/100,bhigh,fhigh/100])-offset
            cov=train_cov(rng,n,2048)
            data=center+rng.normal(size=(len(cov),10))
            regional=[]
            for r,amp in enumerate([flow,fhigh]):
                h,constant=projections[r][(amp+1500)//10]
                np.testing.assert_allclose(h@center+constant,0,rtol=0,atol=1e-8)
                stat=statistic(data,cov,(h,constant))
                regional.append(stat<=cutoff)
            # Independently check the same quadratic form in the original moment basis.
            rows,k=restrictions(flow/100)
            linear=rows@inverse[:5]
            res=linear@data[0]+k
            raw=res@np.linalg.solve(linear@cov[0]@linear.T,res)
            normalized=statistic(data[:1],cov[:1],projections[0][(flow+1500)//10])[0]
            np.testing.assert_allclose(raw,normalized,atol=1e-8,rtol=1e-7)
            accepted=[np.array([statistic(data[:128],cov[:128],p)<=cutoff for p in group]).T
                      for group in projections]
            sizes=[]; covers=[]
            for j,(low,high) in enumerate(zip(*accepted)):
                differences=np.correlate(high.astype(int),low.astype(int),'full')>0
                if j == 0:
                    pairs = (GRID[high,None] - GRID[None,low]).ravel()
                    expected = np.isin(np.arange(-3000,3001,10),pairs)
                    np.testing.assert_array_equal(differences,expected)
                sizes.append(int(differences.sum()))
                covers.append(bool(differences[(fhigh-flow)//10+300]))
            report.append(dict(n_train=n,truth=[blow,bhigh,flow,fhigh],cutoff=float(cutoff),
                               regional_accepts=[int(np.sum(x)) for x in regional],
                               pair_accepts=int(np.sum(regional[0]&regional[1])),pair_trials=len(cov),
                               contrast_accepts=sum(covers),grid_trials=128,grid_size=601,
                               mean_fraction=float(np.mean(sizes)/601),entire_grid=int(np.sum(np.array(sizes)==601)),
                               empty_grid=sizes.count(0),min_grid_size=min(sizes),max_grid_size=max(sizes)))
    return dict(cells=report,grid=GRID.tolist(),window_sha256=hashes,operator_sha256=operator_hash,
                scaled_design_condition=float(np.linalg.cond(columns)))


if __name__=='__main__':
    output=run()
    (HERE/'results.json').write_text(json.dumps(output,indent=2,allow_nan=False)+'\n')
    for c in output['cells']:
        print(c['n_train'],c['truth'],c['regional_accepts'],c['pair_accepts'],c['contrast_accepts'],
              round(c['mean_fraction'],3),c['entire_grid'],c['empty_grid'])
