"""Frozen score-subspace comparison on one archived development data vector."""
import json
import sys
from itertools import product
from pathlib import Path

import numpy as np
from scipy.linalg import block_diag, toeplitz
from scipy.optimize import least_squares
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from joint_gls import B, inverse_root, value, jacobian
from compress_model import load_model, projection


def fit(columns, data, cov):
    white = inverse_root(cov)
    model, target = white @ columns, white @ data
    solutions = [least_squares(lambda x: value(model,x)-target, [B,a,B,b],
                 jac=lambda x: jacobian(model,x), bounds=([1,-10,1,-10],[5,10,5,10]),
                 xtol=1e-12, ftol=1e-12, gtol=1e-12) for a,b in product((-1,0,1),repeat=2)]
    best = min(solutions, key=lambda r:r.cost)
    if not all(r.success for r in solutions) or np.any(best.active_mask):
        raise ValueError("failed multistart or boundary solution")
    return float(100*(best.x[3]-best.x[1])), best.x


def run():
    tables, data, _, windows = load_model()
    original = block_diag(*(t.T for t in tables))
    offset = original[:,5]+original[:,11]
    matrix = original.copy()
    matrix[:,[5,11]] = 0
    centered = data-offset
    corr = toeplitz(.55**np.arange(9))
    for r in (-.15,.20,.45):
        corr = np.kron([[1,r],[r,1]],corr)
    sig = 1e4*np.tile(np.linspace(1.6,.9,9),8)
    cov = corr*np.outer(sig,sig)
    chol = np.linalg.cholesky(cov)
    baseline = json.loads((HERE.parent/'results.json').read_text())
    assert baseline['windows']==windows
    known, full_x = fit(original,data,cov)
    np.testing.assert_allclose(known,baseline['population_contrast'],atol=1e-6)
    rotation,_ = np.linalg.qr(np.random.default_rng(214).normal(size=(72,72)))
    rotated, rotated_x = fit(rotation@matrix, rotation@centered, rotation@cov@rotation.T)
    np.testing.assert_allclose(rotated_x,full_x,rtol=0,atol=2e-5)
    np.testing.assert_allclose(rotated,known,rtol=0,atol=2e-3)
    sizes = (192,384,768)
    arms = {}
    operators = {}
    for name,metric in [('population',cov),('identity',np.eye(72))]:
        op,_ = projection(np.delete(matrix,[5,11],axis=1),metric)
        assert op.shape==(10,72) and np.linalg.matrix_rank(op)==10
        pcov = op@cov@op.T
        target, x = fit(op@matrix,op@centered,pcov)
        # In the metric defining each operator, the discarded square is constant.
        white = inverse_root(metric)
        discarded = np.linalg.norm(white@centered)**2-np.linalg.norm(op@centered)**2
        for p in np.random.default_rng(794).uniform([1,-9,1,-9],[5,9,5,9],(128,4)):
            residual = data-value(original,p)
            np.testing.assert_allclose(residual,centered-value(matrix,p),rtol=1e-11,atol=1e-7)
            np.testing.assert_allclose(np.linalg.norm(white@residual)**2,
                                       np.linalg.norm(op@residual)**2+discarded,rtol=1e-11)
        if name=='population':
            np.testing.assert_allclose(x,full_x,atol=2e-5,rtol=0)
        operators[name]=op
        arms[name]=dict(target=target,shift_from_full=target-known,stream_contrasts={n:[] for n in sizes})
    for seed in np.random.SeedSequence(20261205).spawn(192):
        noise = np.random.default_rng(seed).standard_normal((768,72))@chol.T
        for name,op in operators.items():
            reduced = noise@op.T
            for n in sizes:
                result,_ = fit(op@matrix,op@centered,np.cov(reduced[:n],rowvar=False))
                arms[name]['stream_contrasts'][n].append(result)
    return summarize(known,baseline,arms,windows)


def summarize(known,baseline,arms,windows):
    sizes = (192,384,768)
    all_arms = {'full':dict(target=known,stream_contrasts={n:baseline['contrasts_in_stream_order'][str(n)] for n in sizes}),**arms}
    for arm in all_arms.values():
        arm['summary']={}
        for n,draws in arm['stream_contrasts'].items():
            errors = np.asarray(draws)-arm['target']
            rmse = float(np.sqrt(np.mean(errors**2)))
            k = int(np.sum(np.asarray(draws)*arm['target']<0))
            ci = binomtest(k,len(draws)).proportion_ci()
            arm['summary'][n]=dict(rmse_own=rmse,opposite=k,opposite_fraction_ci95=[ci.low,ci.high],
                                    contrast_quantiles=np.percentile(draws,[2.5,50,97.5]).tolist())
    # Resample the same stream indices across arms. Each size is summarized separately.
    indices = np.random.default_rng(16741).integers(192,size=(10000,192))
    for n in sizes:
        full_errors = np.asarray(all_arms['full']['stream_contrasts'][n])-known
        full_boot = np.sqrt(np.mean(full_errors[indices]**2,axis=1))
        for arm in arms.values():
            draws = np.asarray(arm['stream_contrasts'][n])
            centered = draws-arm['target']
            difference = np.sqrt(np.mean(centered[indices]**2,axis=1))-full_boot
            arm['summary'][n].update(
                rmse_to_full_population=float(np.sqrt(np.mean((draws-known)**2))),
                paired_rmse_difference_ci95=np.percentile(difference,[2.5,97.5]).tolist())
    return dict(arms=all_arms,windows=windows)


if __name__=='__main__':
    print(json.dumps(run(),indent=2,allow_nan=False))
