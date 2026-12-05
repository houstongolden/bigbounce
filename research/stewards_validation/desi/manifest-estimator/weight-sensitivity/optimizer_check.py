"""Search the full four-dimensional physical box on selected covariance draws."""
import json

import numpy as np
from scipy.linalg import block_diag, solve_triangular, toeplitz
from scipy.optimize import differential_evolution, least_squares

from experiment import HERE, load_model, solve


def audit():
    result=json.loads((HERE/'results.json').read_text())
    tables,data,_,_=load_model()
    basis=block_diag(*(tab.T for tab in tables))
    corr=toeplitz(.55**np.arange(9))
    for r in (-.15,.20,.45):
        corr=np.kron([[1,r],[r,1]],corr)
    sigma=1e4*np.tile(np.linspace(1.6,.9,9),8)
    L=np.linalg.cholesky(corr*np.outer(sigma,sigma))
    streams=np.random.SeedSequence(20261205).spawn(192)
    values=np.array(result['contrasts_in_stream_order']['384'])
    sample=np.argsort(values)[[0,5,95,186,191]]
    rows=[]
    for i in sample:
        training=np.random.default_rng(streams[i]).normal(size=(768,72))@L.T
        cov=np.cov(training[:384],rowvar=False)
        factor=np.linalg.cholesky(cov)
        X=solve_triangular(factor,basis,lower=True)
        y=solve_triangular(factor,data,lower=True)
        def residuals(x):
            # A separate coefficient implementation in physical parameter order.
            pars=np.atleast_2d(x).reshape(4,-1)
            coeff=[]
            for b,g in ((pars[0],pars[1]),(pars[2],pars[3])):
                u=100*g*(b-1.6)
                coeff.extend([b*b,b*u,u*u,b,u,np.ones_like(b)])
            return X@np.stack(coeff)-y[:,None]
        def obj(x):
            return np.sum(residuals(x)**2,axis=0)
        bounds=[(1,5),(-10,10)]*2
        fits=[]
        for seed in (4007,9103,15241):
            out=differential_evolution(obj,bounds,seed=seed,vectorized=True,updating='deferred',
                                       popsize=16,tol=1e-11,polish=False,maxiter=500)
            if not out.success:
                raise RuntimeError(out.message)
            polished=least_squares(lambda x:residuals(x)[:,0],out.x,bounds=np.transpose(bounds),
                                   xtol=1e-13,ftol=1e-13,gtol=1e-13)
            fits.append((2*polished.cost,100*(polished.x[3]-polished.x[1])))
        best=min(fits)
        canon=solve(tables,data,cov)
        np.testing.assert_allclose(best[0],canon['joint_chi2'],rtol=0,atol=1e-8)
        np.testing.assert_allclose(best[1],values[i],rtol=0,atol=2e-4)
        rows.append(dict(stream=int(i),canonical_contrast=float(values[i]),canonical_chi2=canon['joint_chi2'],
                         independent_chi2=best[0], independent_contrast=best[1],
                         three_searches=fits))
    return rows


if __name__=='__main__':print(json.dumps(audit(),indent=2,allow_nan=False))
