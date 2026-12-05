"""Project regional physical curves through finite-training Gaussian confidence ellipsoids."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import f as fisher

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from nonlinear_coverage import P, templates, value

GRID=np.arange(-1500,1501,10)
TRUTHS=[(2.3,2.6,0,0),(2.3,2.6,-50,50),(1.6,2.6,-50,50)]
NTRIAL=2048
NGRID=128
MID=3.
HALF=1.5


def xi(b,f):
    v=(f/100)*(b-P)
    return np.array([b*b,b*v,v*v,b,v])


def train(rng,n):
    batches=[]
    for _ in range(NTRIAL//32):
        a=rng.standard_normal((32,n,10))
        a-=a.mean(axis=1,keepdims=True)
        batches.append(a.transpose(0,2,1)@a/(n-1))
    return np.concatenate(batches)


def inverse_distance(d, inv):
    return np.einsum("ni,nij,nj->n",d,inv,d)


def minimum(f, data, inv, transform):
    # In centered z=b-3, residual = az²+bz+c. Differentiating the squared norm
    # gives cubic 2(a·a)z³+3(a·b)z²+(b·b+2a·c)z+b·c in the sample metric.
    c0 = transform@xi(MID,f)
    plus,minus=[transform@xi(MID+t,f) for t in (1,-1)]
    a=(plus+minus)/2-c0
    b=(plus-minus)/2
    c=c0-data
    ai,bi=inv@a,inv@b
    leading=2*(ai@a)
    companion=np.zeros((len(data),3,3))
    companion[:,1,0]=companion[:,2,1]=1
    companion[:,0,0]=-3*(ai@b)/leading
    companion[:,0,1]=-((bi@b)+2*np.sum(c*ai,axis=1))/leading
    companion[:,0,2]=-np.sum(c*bi,axis=1)/leading
    roots=np.linalg.eigvals(companion)
    allowed=(np.abs(roots.imag)<1e-7)&(np.abs(roots.real)<=HALF)
    z=np.column_stack((np.full(len(data),-HALF),np.full(len(data),HALF),np.where(allowed,roots.real,0.)))
    residual=z[:,:,None]**2*a+z[:,:,None]*b+c[:,None,:]
    scores=np.einsum("nki,nij,nkj->nk",residual,inv,residual)
    scores[:,2:]=np.where(allowed,scores[:,2:],np.inf)
    return scores.min(axis=1)


def direct(f,data,inv,transform):
    def distance(b):
        residual=transform@xi(b,f)-data
        return residual@inv@residual
    grid=np.linspace(1.5,4.5,1001)
    vals=np.array([distance(b) for b in grid])
    candidates=[vals[0],vals[-1]]
    for i in np.flatnonzero((vals[1:-1]<=vals[:-2])&(vals[1:-1]<=vals[2:]))+1:
        candidates.append(minimize_scalar(distance,bounds=(grid[i-1],grid[i+1]),method="bounded",
                                          options={"xatol":1e-13}).fun)
    return min(candidates)


def run():
    matrix,windows,operator=templates()
    design=matrix[:,[0,1,2,3,4,6,7,8,9,10]]*np.tile([1,100,10000,1,100],2)
    inverse=np.linalg.inv(design)
    axes=[]
    for r in range(2):
        u,s,vh=np.linalg.svd(inverse[5*r:5*r+5],full_matrices=False)
        axes.append((vh,u.T/s[:,None]))
    offset=matrix[:,5]+matrix[:,11]
    rng=np.random.default_rng(819347)
    results=[]; worst=0.
    for n in (16,401):
        cutoff=5*(n-1)/(n-5)*fisher.ppf(.975,5,n-5)
        for bl,bh,fl,fh in TRUTHS:
            center=value(matrix,[bl,fl/100,bh,fh/100])-offset
            cov=train(rng,n)
            observed=center+rng.standard_normal((NTRIAL,10))
            truth_hits=[]; amp_hits=[]; masks=[]
            for region,(bias,amp) in enumerate(((bl,fl),(bh,fh))):
                vh,transform=axes[region]
                np.testing.assert_allclose(vh@center,transform@xi(bias,amp),rtol=1e-9,atol=1e-8)
                obs=observed@vh.T
                precision=np.linalg.inv(vh@cov@vh.T)
                exact=inverse_distance(obs-transform@xi(bias,amp),precision)
                best=minimum(amp,obs,precision,transform)
                if np.any(best>exact+1e-7):
                    raise ArithmeticError("minimization excludes feasible true bias")
                truth_hits.append(exact<=cutoff);amp_hits.append(best<=cutoff)
                mask=[]
                for f in GRID:
                    dist=minimum(f,obs[:NGRID],precision[:NGRID],transform)
                    if f in (-1500,-50,0,50,1500):
                        idx=(f//10)%NGRID
                        err=abs(dist[idx]-direct(f,obs[idx],precision[idx],transform))
                        worst=max(worst,err)
                        np.testing.assert_allclose(err,0.,atol=1e-7)
                    mask.append(dist<=cutoff)
                masks.append(np.array(mask).T)
            sets=np.array([np.correlate(high.astype(int),low.astype(int),"full")>0
                           for low,high in zip(*masks)])
            sizes=sets.sum(axis=1)
            spans=[10*(np.ptp(np.flatnonzero(row))) for row in sets if row.any()]
            results.append(dict(n=n,truth=[bl,bh,fl,fh],cutoff=float(cutoff),
                true_point_counts=[int(a.sum()) for a in truth_hits],
                projected_regional_counts=[int(a.sum()) for a in amp_hits],
                projected_pair_count=int((amp_hits[0]&amp_hits[1]).sum()),
                contrast_count=int(sets[:,300+(fh-fl)//10].sum()),grid_inversions=NGRID,
                retained_fraction=float(sizes.mean()/601),mean_grid_points=float(sizes.mean()),
                full_fraction=float(np.mean(sizes==601)),empty_fraction=float(np.mean(sizes==0)),
                mean_nonempty_hull_span=float(np.mean(spans))))
    return dict(protocol="38087c57",seed=819347,trials_per_cell=NTRIAL,
        max_direct_minimum_abs_error=worst,window_sha256=windows,operator_sha256=operator,
        reject_for_blind_use=any(c["retained_fraction"]>.5 for c in results if c["truth"][0]!=P),cells=results)


if __name__=="__main__":
    print(json.dumps(run(),indent=2,allow_nan=False))
