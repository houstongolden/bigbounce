"""Evaluate the frozen 96+288 procedure against paired full 384-draw fits."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import block_diag, toeplitz
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'compression'))
from compare import fit, load_model, projection


def freeze(model_columns, pilot_rows):
    empirical = np.cov(pilot_rows,rowvar=False)
    metric = (empirical+np.diag(np.diag(empirical)))/2
    op,_ = projection(model_columns,metric)
    assert op.shape==(10,72) and np.linalg.matrix_rank(op)==10
    op.setflags(write=False)
    return op


def score(values, target, indices):
    errors = values-target
    k = int(np.count_nonzero(values*target<0))
    ci = binomtest(k,len(values)).proportion_ci()
    return dict(rmse=float(np.sqrt(np.mean(errors**2))),mean_error=float(np.mean(errors)),
                mean_error_boot_ci95=np.percentile(errors[indices].mean(axis=1),[2.5,97.5]).tolist(),
                contrast_quantiles=np.percentile(values,[2.5,50,97.5]).tolist(),
                abs_error_p95=float(np.percentile(abs(errors),95)),opposite_sign=k,
                opposite_fraction_ci95=[ci.low,ci.high])


def run():
    archive = json.loads((HERE.parent/'results.json').read_text())
    tables, target, _, hashes = load_model()
    assert hashes==archive['windows']
    matrix = block_diag(*(t.T for t in tables))
    centered = target-matrix[:,5]-matrix[:,11]
    matrix[:,[5,11]] = 0
    columns = np.delete(matrix,[5,11],axis=1)
    corr = toeplitz(.55**np.arange(9))
    for r in (-.15,.20,.45):
        corr = np.kron([[1,r],[r,1]],corr)
    sig = 1e4*np.tile(np.linspace(1.6,.9,9),8)
    cov = corr*np.outer(sig,sig)
    chol = np.linalg.cholesky(cov)
    known,_ = fit(matrix,centered,cov)
    np.testing.assert_allclose(known,archive['population_contrast'],atol=1e-4)
    rows, failures = [], []
    for i,seed in enumerate(np.random.SeedSequence(20261205).spawn(192)):
        draws = np.random.default_rng(seed).standard_normal((384,72))@chol.T
        pilot, training = draws[:96],draws[96:]
        assert len(training)==288 and not np.shares_memory(pilot,training)
        op = freeze(columns,pilot)
        model,data = op@matrix,op@centered
        try:
            full,_ = fit(matrix,centered,np.cov(draws,rowvar=False))
            np.testing.assert_allclose(full,archive['contrasts_in_stream_order']['384'][i],atol=.003,rtol=0)
            trained,_ = fit(model,data,np.cov(training@op.T,rowvar=False))
            exact,_ = fit(model,data,op@cov@op.T)
            rows.append([i,full,trained,exact])
        except ValueError as exc:
            failures.append([i,str(exc)])
    values = np.array(rows)[:,1:].T
    indices = np.random.default_rng(7811).integers(len(rows),size=(10000,len(rows)))
    summary = {k:score(v,known,indices) for k,v in zip(('full','pilot','exact_reduced_diagnostic'),values)}
    diff = np.diff(np.sqrt(np.mean((values[:2,indices]-known)**2,axis=2)),axis=0)[0]
    return dict(protocol='3555ec945f0a41fcfc6511afa97d8e41888d8440',windows=hashes,full_target=known,
                failures=failures,summary=summary,rmse_difference_ci95=np.percentile(diff,[2.5,97.5]).tolist(),
                improved=bool(len(rows)==192 and np.percentile(diff,97.5)<0),
                column_order=['stream','full','pilot','exact_reduced_diagnostic'],rows=rows)


if __name__=='__main__':
    print(json.dumps(run(),indent=2,allow_nan=False))
