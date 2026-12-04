"""Measure affine template compression for the actual development mock and windows."""
from pathlib import Path
import json
import sys

import numpy as np
from scipy.linalg import block_diag, cholesky, solve_triangular, toeplitz
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'fit-dev'))
from matched_response import B, P, ROOT as FIT, background, forward_basis, kernel, predict, sha


def load_model():
    measured = json.loads((FIT/'fft-full.json').read_text())
    basis, data, grid, inputs = [], [], [], {}
    _, rate = background()
    for latitude in ('low','high'):
        grouped = []
        for cap in ('NGC','SGC'):
            stem='window-mock1-'+cap+'-'+latitude
            matrix, kin, kout, digest = kernel(stem)
            grouped.append(forward_basis(kin,matrix,rate))
            inputs[stem]=digest
            band=measured['splits'][cap+'_'+latitude]
            for ell, k in zip((0,2),kout):
                np.testing.assert_allclose(k,band['k'],rtol=1e-11)
                data.extend(band[f'P{ell}'])
                grid.extend((latitude,cap,ell,float(w)) for w in k)
        basis.append(np.concatenate(grouped,axis=1))
    return basis, np.array(data), grid, inputs


def projection(columns, covariance):
    chol=cholesky(covariance,lower=True)
    white=solve_triangular(chol,columns,lower=True)
    normalized=white/np.linalg.norm(white,axis=0)
    u,s,_=np.linalg.svd(normalized,full_matrices=False)
    rank=int(np.count_nonzero(s>s[0]*1e-12))
    operator=solve_triangular(chol.T,u[:,:rank],lower=False).T
    return operator,s


def inverse_root(cov):
    return solve_triangular(cholesky(cov,lower=True),np.eye(len(cov)),lower=True)


def contrast_sd(jac,cov):
    deriv=inverse_root(cov)@jac
    fisher=deriv.T@deriv
    direction=np.array([0.,-1.,0.,1.])
    return float(np.sqrt(direction@np.linalg.solve(fisher,direction)))


def run():
    tables,data,grid,inputs=load_model()
    # Zero-th-order in b and u supplies the single known affine offset.
    origin=np.concatenate([table[5] for table in tables])
    columns=block_diag(*(table[:5].T for table in tables))
    deriv=block_diag(*(np.column_stack((2*B*t[0]+t[3],(B-P)*(B*t[1]+t[4]))) for t in tables))
    def model(params):
        return np.concatenate([predict(t,*params[2*i:2*i+2]) for i,t in enumerate(tables)])

    equal=np.eye(len(data))*1e8
    # One declared, artificial covariance to see what a wrong projection can cost.
    corr=toeplitz(.65**np.arange(9))
    for rho in (-.20,.12,.35):  # multipole, cap, then latitude
        corr=np.kron([[1.,rho],[rho,1.]],corr)
    sig=np.tile(np.repeat([1.,1.4],9)*np.tile(np.linspace(2.5,.8,9),2),4)*1e4
    covariance_cases={'equal':equal,'correlated_example':corr*np.outer(sig,sig)}
    report,arrays={},dict(offset=origin)
    rng=np.random.default_rng(20261204)
    trial=rng.uniform([1.05,-800,1.05,-800],[4.95,800,4.95,800],(512,4))
    fiducial=np.array([B,0.,B,0.])
    for name,cov in covariance_cases.items():
        op,s=projection(columns,cov)
        white=inverse_root(cov)
        assert op.shape==(10,72)
        np.testing.assert_allclose(op@cov@op.T,np.eye(10),atol=4e-12)
        # The dropped squared norm can be added back when checking absolute fit.
        at_ref=data-model(fiducial)
        dropped=float(np.linalg.norm(white@at_ref)**2-np.linalg.norm(op@at_ref)**2)
        max_abs=0.
        max_rel=0.
        for params in trial:
            residual=data-model(params)
            full=np.linalg.norm(white@residual)**2
            projected=np.linalg.norm(op@residual)**2+dropped
            max_abs=max(max_abs,abs(full-projected))
            max_rel=max(max_rel,abs(full-projected)/max(1.,full))
            np.testing.assert_allclose(projected,full,atol=3e-9,rtol=1e-11)
        def estimate(matrix):
            guesses=([B,f,B,-f] for f in (-100.,0.,100.))
            fits=[least_squares(lambda x:matrix@(data-model(x)),g,
                     bounds=([1.,-1000.,1.,-1000.],[5.,1000.,5.,1000.]),
                     ftol=2e-14,xtol=2e-14,gtol=1e-12) for g in guesses]
            if not all(r.success and not np.any(r.active_mask) for r in fits):
                raise ValueError('failed to find interior fit')
            return min(fits,key=lambda r:r.cost).x
        fitted=estimate(white); reduced=estimate(op)
        np.testing.assert_allclose(reduced,fitted,rtol=1e-5,atol=2e-3)
        arrays['project_'+name]=op
        report[name]=dict(rank=op.shape[0],normalized_singular_values=s.tolist(),
                          max_chi_square_difference_after_offset=max_abs,max_scaled_chi_square_difference=max_rel,
                          discarded_chi_square=dropped,
                          full_fit=fitted.tolist(),reduced_fit=reduced.tolist(),
                          high_minus_low_full=float(fitted[3]-fitted[1]),
                          high_minus_low_reduced=float(reduced[3]-reduced[1]))
    # Check the reference against the previously published independent bias profiles.
    old=json.loads((FIT/'mock1-development-fit.json').read_text())['results']
    for i,lat in enumerate(('low','high')):
        v=next(x for x in old if x['window']==lat and x['latitude']==lat and x['excluded_low_bins']==0)
        np.testing.assert_allclose(report['equal']['reduced_fit'][2*i+1],v['independent_profile']['fnl'],atol=2e-3)
    alt=covariance_cases['correlated_example']
    # Freeze the equal-weight operator first, then use the correct compressed covariance.
    p=arrays['project_equal']
    optimal=contrast_sd(deriv,alt)
    mismatched=contrast_sd(p@deriv,p@alt@p.T)
    if mismatched<optimal*(1-1e-10): raise ValueError('information increased after compression')
    store=ROOT/'mock1-compression.npz'
    np.savez_compressed(store,**arrays)
    return dict(scope='fixed CAMB Kaiser template, bias and PNG per latitude; single development mock',
                basis_order=['b^2','b*u','u^2','b','u'],u='fNL*(b-1.6)',fit_order=['b_low','fNL_low','b_high','fNL_high'],
                bands=72,nonlinear_parameters=4,trial_points=len(trial),input_bins=grid,windows_sha256=inputs,
                data_sha256=sha(FIT/'fft-full.json'),model_sha256=sha(FIT/'matched_response.py'),
                projected_operators_sha256=sha(store),scenarios=report,wrong_metric=dict(
                    optimal_contrast_sd=optimal,equal_projection_with_true_reduced_cov_sd=mismatched,
                    sd_ratio=mismatched/optimal),estimated_covariance_scatter_ratio_for_401_training_at_10_bins=float(np.sqrt(1+6/(401-6-2))))


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
