"""Resample crossed tracer strata jointly across both allocations and all shells."""
import json
from pathlib import Path
import sys

import numpy as np


def variances(x):
    _, n, m, _ = x.shape
    row, col = x.mean(axis=2), x.mean(axis=1)
    resid = x-row[:, :, None]-col[:, None, :]+x.mean(axis=(1,2))[:,None,None]
    interaction = (resid**2).sum(axis=(1,2))/((n-1)*(m-1))
    return row.var(axis=1,ddof=1)/n + col.var(axis=1,ddof=1)/m - interaction/(n*m)


root = json.loads(Path(sys.argv[1]).read_text())
bank = np.asarray(root["counts_minus_fkp_points"], dtype=float)
assert bank.shape == (39,32,9)
def resample(stratified):
    rng = np.random.default_rng(2026120674)
    ratios = []
    for _ in range(64):
        if stratified:
            q = np.concatenate([rng.integers(0,32,size=(64,32)),rng.integers(32,39,size=(64,7))],axis=1)
            l = np.concatenate([rng.integers(0,25,size=(64,25)),rng.integers(25,32,size=(64,7))],axis=1)
        else:
            q = rng.integers(0,39,size=(64,39))
            l = rng.integers(0,32,size=(64,32))
        draw = bank[q[:,:,None],l[:,None,:]]
        balanced = variances(draw[:,:32])
        minimax = variances(draw[:,:,:25])
        valid = np.all((balanced > 0) & (minimax > 0),axis=1)
        ratios.extend(np.sqrt(minimax[valid]/balanced[valid]))
    ratio = np.asarray(ratios)
    assert len(ratio) > 0
    return {"valid_draws":len(ratio),
            "per_shell_quantiles":np.quantile(ratio,[.05,.5,.95],axis=0).tolist(),
            "worst_shell_quantiles":np.quantile(ratio.max(axis=1),[.05,.5,.95]).tolist(),
            "proportion_meeting_both_point_criteria":float(np.mean((ratio[:,0]<=.95)&(ratio.max(axis=1)<=1.05)))}


out = {"interpretation":"exploratory resampling sensitivity, not a calibrated confidence interval",
       "seed":2026120674,"draws_per_method":4096,"fixed_prefix_strata":resample(True),
       "exchangeable_prefix_assignment":resample(False)}
Path(sys.argv[2]).write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
