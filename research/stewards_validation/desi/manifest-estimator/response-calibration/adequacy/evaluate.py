"""Conditional paired-fit checks on the mock-1 mask and known synthetic noise law."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import block_diag, toeplitz
from scipy.ndimage import minimum_filter
from scipy.optimize import differential_evolution, least_squares
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]/'calibration'))
from compress_model import load_model
from nonlinear_coverage import coefficients, P

N = 512
DRAWS = 500000


def theta(b, f):
    return np.asarray(coefficients(b, f)[0][:5])


class Region:
    def __init__(self, table):
        self.q, self.r = np.linalg.qr(table[:5].T/1e4)
        assert np.linalg.matrix_rank(self.r) == 5
        self.product = np.linalg.inv(self.r)[4]
        self.bgrid, self.fgrid = np.meshgrid(np.linspace(1,5,33),np.linspace(-10,10,81),indexing='ij')
        self.grid = (self.r @ theta(self.bgrid.ravel(), self.fgrid.ravel())).T

    def fit(self, y, audit=False):
        def residual(x):
            return self.r @ theta(*x)-y

        def physical(z):
            b, k = z
            v = 100*k
            return self.r@np.array([b*b,b*v,v*v,b,v])-y

        def derivative(z):
            b, k = z
            return self.r@np.array([[2*b,0],[100*k,100*b],[0,20000*k],[1,0],[0,100]])

        distances = np.sum((self.grid-y)**2,axis=1).reshape(self.bgrid.shape)
        minima = np.flatnonzero(distances == minimum_filter(distances,size=3,mode='nearest'))
        order = minima[np.argsort(distances.flat[minima])[:5]]
        candidates = []
        for i in order:
            b = self.bgrid.flat[i]
            start = [b,self.fgrid.flat[i]*(b-P)]
            candidates.append(start)
            fit = least_squares(physical,start,jac=derivative,bounds=([1,-34],[5,34]),
                                ftol=1e-12,xtol=1e-12,gtol=1e-11,max_nfev=200)
            b,k = fit.x
            if fit.success and abs(k)<=10*abs(b-P):
                candidates.append(fit.x)
        # In (b,k=u/100) the feasible set is two triangles meeting at (P,0).
        # On each straight edge the residual is quadratic, so inspect all real
        # stationary points of its squared norm in addition to both endpoints.
        for edge_b in [1.,5.]:
            h = 10*abs(edge_b-P)
            triangle = np.array([[P,0.],[edge_b,-h],[edge_b,h]])
            for left,right in zip(triangle,np.roll(triangle,-1,axis=0)):
                mid,step = (left+right)/2,(right-left)/2
                c = physical(mid)
                plus,minus = physical(right),physical(left)
                aa,bb = (plus+minus)/2-c,(plus-minus)/2
                roots = np.roots([2*(aa@aa),3*(aa@bb),bb@bb+2*(aa@c),bb@c])
                candidates.extend([left,right])
                candidates.extend(mid+step*z.real for z in roots if abs(z.imag)<1e-9 and abs(z.real)<1)
        best = min(candidates,key=lambda z:np.linalg.norm(physical(z)))
        score = np.linalg.norm(physical(best))**2
        gap = None
        if audit:
            # Independent global search in b and F/100, using the raw objective.
            def objective(x):
                r = residual(x)
                return r@r
            alt = differential_evolution(objective,[(1,5),(-10,10)],seed=71123,
                                         tol=1e-10,popsize=20,polish=True)
            gap = abs(score-alt.fun)
            if gap > 2e-6:
                # DE can settle in a higher basin. Certify agreement with another
                # independent search including the lower-fit neighborhood.
                alt2 = differential_evolution(objective,[(1,5),(-10,10)],seed=9231,
                          x0=[best[0], np.clip(best[1]/(best[0]-P),-10,10) if best[0]!=P else 0],tol=1e-11,popsize=35,polish=True)
                gap = abs(score-min(alt.fun,alt2.fun))
            assert gap < 2e-6, (gap,score,alt.fun)
        return 100*best[1],score,gap


def counts(x, n):
    return dict(count=int(x),trials=n,upper_one_sided_95=float(beta.ppf(.95,x+1,n-x)) if x<n else 1.)


def run():
    tables,data,_,hashes=load_model()
    regions=[Region(t) for t in tables]
    q=block_diag(*(r.q for r in regions))
    np.testing.assert_allclose(q.T@q,np.eye(10),atol=1e-12)
    y=(data-np.r_[tables[0][5],tables[1][5]])/1e4
    compressed=q.T@y
    observed_fits=[r.fit(c,True) for r,c in zip(regions,np.split(compressed,2))]
    measured_gain=sum(f[1] for f in observed_fits)
    measured_relaxed=np.diff([r.product@c for r,c in zip(regions,np.split(compressed,2))]).item()
    measured_gap=measured_relaxed-(observed_fits[1][0]-observed_fits[0][0])
    prior=json.loads((HERE.parent/'product-contrast.json').read_bytes())['same_weight_comparison']
    np.testing.assert_allclose(measured_gain,prior['physical_chi2']-prior['relaxed_chi2'],atol=1e-8)
    np.testing.assert_allclose(prior['relaxed_chi2'], np.sum((y-q@compressed)**2),atol=1e-9)
    paired=json.loads((HERE.parents[1]/'synthetic-fixture/receipt.json').read_bytes())['identity']
    truthfit=[(paired[k]['b'],paired[k]['fnl']) for k in ['low','high']]
    corr=toeplitz(.55**np.arange(9))
    for rho in (-.15,.20,.45):
        corr=np.kron([[1.,rho],[rho,1.]],corr)
    sigma=np.tile(np.linspace(1.6,.9,9),8)
    root=np.linalg.cholesky(corr*np.outer(sigma,sigma))
    projected=q.T@root
    cov=projected@projected.T
    eig=np.linalg.eigvalsh(cov)
    rng=np.random.default_rng(648913)
    extreme=0
    for _ in range(DRAWS//10000):
        extreme+=int(((rng.standard_normal((10000,10))**2)@eig>=measured_gain).sum())
    rng=np.random.default_rng(940137)
    checks=[]; worst=max(f[2] for f in observed_fits)
    for truth in [truthfit,[(2.3,0),(2.6,0)],[(2.3,-50),(2.6,50)]]:
        means=np.concatenate([r.r@theta(b,f/100) for r,(b,f) in zip(regions,truth)])
        noise=rng.standard_normal((N,72))@projected.T
        gains=[]; gaps=[]
        for i,(row,eps) in enumerate(zip(noise+means,noise)):
            parts=np.split(row,2)
            fits=[r.fit(c,i in (0,127,511)) for r,c in zip(regions,parts)]
            score=sum(f[1] for f in fits)
            assert score <= eps@eps+1e-7
            relaxed=np.diff([r.product@c for r,c in zip(regions,parts)]).item()
            gaps.append(relaxed-(fits[1][0]-fits[0][0]))
            gains.append(score)
            if fits[0][2] is not None:
                worst=max(worst,*(f[2] for f in fits))
        checks.append(dict(truth=truth,gain=counts(np.sum(np.asarray(gains)>=measured_gain),N),
                         absolute_gap=counts(np.sum(np.abs(gaps)>=abs(measured_gap)),N),
                         gain_q95=float(np.quantile(gains,.95)),gap_abs_q95=float(np.quantile(np.abs(gaps),.95))))
    return dict(protocol='11f53f10',window_sha256=hashes,observed_gain=measured_gain,
                observed_product_gap=measured_gap,uniform_envelope=counts(extreme,DRAWS),
                eigenvalues=eig.tolist(),max_solver_check_gap=worst,conditional_checks=checks)


if __name__=='__main__':
    out=run()
    (HERE/'results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print(out['observed_gain'],out['observed_product_gap'],out['uniform_envelope'],out['conditional_checks'])
