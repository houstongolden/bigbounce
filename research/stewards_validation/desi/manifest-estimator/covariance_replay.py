"""Generate independent synthetic training vectors and check the measured mock1 development fit."""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import block_diag, toeplitz
from scipy.optimize import minimize

from covariance_package import ORDER, build
from estimate import HERE, POLICY, checksum, fit_bands, publish

N = 384
SEED = 240615


def save(path, obj):
    publish(path,(json.dumps(obj,allow_nan=False)+"\n").encode())


def generate(out):
    out.mkdir(exist_ok=True,parents=True)
    ids = [f"synthetic-training-{n:03d}" for n in range(N)]
    corr = toeplitz(.55**np.arange(9))
    for rho in [-.15,.20,.45]:
        corr = np.kron([[1.,rho],[rho,1.]],corr)
    sigma = 1e4*np.tile(np.linspace(1.6,.9,9),8)
    samples = np.random.default_rng(SEED).standard_normal((N,72)) @ np.linalg.cholesky(corr*np.outer(sigma,sigma)).T
    import io
    buf = io.StringIO()
    writer = csv.writer(buf,lineterminator="\n")
    writer.writerow(["realization",*ORDER])
    writer.writerows([name,*row] for name,row in zip(ids,samples))
    csvfile = out/"training.csv"
    publish(csvfile,buf.getvalue().encode())
    save(out/"training.json",dict(version="training-bandpowers/v1",measurement_policy_sha256=POLICY,
         training_kind="synthetic",provenance=f"{N} independent zero-mean Gaussian vectors; PCG64 seed {SEED}; no catalog inputs",
         independent_realization_ids=ids,ensemble=dict(path=csvfile.name,sha256=checksum(csvfile))))
    artifact = out/"covariance.json"
    save(artifact,build(out/"training.json"))
    doc = json.loads((HERE/"mock1.manifest.json").read_text())
    doc.update(version="two-cap-joint-development/v1",covariance=dict(path=artifact.name,sha256=checksum(artifact)))
    save(out/"fit.json",doc)


def check(out):
    sys.path.insert(0,str(HERE.parent/"calibration"))
    from compress_model import load_model, predict
    from estimate import FIT
    tables, data, _, _ = load_model()
    bands = json.loads((FIT/"fft-full.json").read_text())["splits"]
    cov = np.array(json.loads((out/"covariance.json").read_text())["covariance"])
    def dense(params):
        return np.concatenate([predict(table,params[i*2],100*params[i*2+1]) for i,table in enumerate(tables)])
    precision = np.linalg.inv(cov)
    def objective(x):
        residual = data-dense(x)
        return residual@precision@residual
    fits = [minimize(objective,seed,method="Powell",bounds=[(1,5),(-10,10)]*2,
                     options=dict(ftol=1e-13,xtol=1e-11)) for seed in
            ([2,0,2,0],[2,-1,2,1],[2,1,2,-1])]
    best = min(fits,key=lambda result:result.fun)
    assert best.success
    joint = fit_bands(bands,cov)
    x = [joint["low"]["b"],joint["low"]["fnl"]/100,joint["high"]["b"],joint["high"]["fnl"]/100]
    np.testing.assert_allclose(x,best.x,rtol=0,atol=3e-5)
    np.testing.assert_allclose(joint["joint_chi2"],best.fun,rtol=1e-11)
    null = minimize(lambda z:objective([z[0],z[1],z[2],z[1]]),[2.,0.,2.],
                    method="Powell",bounds=[(1,5),(-10,10),(1,5)],options=dict(ftol=1e-13,xtol=1e-11))
    assert null.success
    np.testing.assert_allclose(joint["zero_contrast_profile"]["chi2"],null.fun,rtol=1e-11)
    identity = fit_bands(bands,1e8*np.eye(72))
    old = fit_bands(bands)
    for side in ("low","high"):
        np.testing.assert_allclose(identity[side]["fnl"],old[side]["fnl"],rtol=0,atol=.003)
    block = fit_bands(bands,block_diag(cov[:36,:36],cov[36:,36:]))
    return dict(synthetic_training_size=N,seed=SEED,artifact_sha256=checksum(out/"covariance.json"),
                joint=joint,independent_dense_Powell_x=best.x.tolist(),dense_chi2=float(best.fun),dense_null_chi2=float(null.fun),
                block_diagonal=block,identity=identity, condition_number=float(np.linalg.cond(cov)),
                contrast_by_case={k:v["high"]["fnl"]-v["low"]["fnl"] for k,v in
                                  (("joint",joint),("omit_cross",block),("identity",identity))})


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    args=p.parse_args()
    generate(args.directory)
    print(json.dumps(check(args.directory),indent=2))
