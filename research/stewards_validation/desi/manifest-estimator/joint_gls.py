"""Four-parameter bounded development fit with the full inter-latitude covariance."""
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import block_diag
from scipy.optimize import least_squares

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"calibration"))
from compress_model import B, inverse_root
from nonlinear_coverage import value, jacobian


def solve(bases, target, covariance):
    # The likelihood-relevant model uses six polynomial coefficients per latitude.
    white = inverse_root(covariance)
    model = white @ block_diag(*(table.T for table in bases))
    data = white @ target
    # nonlinear_coverage expresses fNL in hundreds for numerical conditioning.
    results = [least_squares(lambda x:value(model,x)-data,[B,a,B,b],
                 jac=lambda x:jacobian(model,x),bounds=([1,-10,1,-10],[5,10,5,10]),
                 xtol=1e-12,ftol=1e-12,gtol=1e-12) for a,b in product((-1,0,1),repeat=2)]
    if not all(result.success for result in results):
        raise ValueError("joint multistart failed")
    best = min(results,key=lambda result:result.cost)
    if np.any(best.active_mask):
        raise ValueError("joint optimum at parameter bound")
    # At zero contrast the nuisance parameters are two biases and a common amplitude.
    def expand(z):
        return [z[0],z[1],z[2],z[1]]
    nulls = [least_squares(lambda z:value(model,expand(z))-data,[B,seed,B],
                          bounds=([1,-10,1],[5,10,5]),xtol=1e-12,ftol=1e-12,gtol=1e-12)
             for seed in (-1,0,1)]
    null = min(nulls,key=lambda result:result.cost)
    if not all(result.success for result in nulls) or np.any(null.active_mask) or null.cost < best.cost-1e-8:
        raise ValueError("null profile inconsistent with joint fit")
    return {side:dict(b=float(best.x[2*i]),fnl=float(100*best.x[2*i+1]))
            for i,side in enumerate(("low","high"))} | {"joint_chi2":float(2*best.cost),
                "zero_contrast_profile":dict(b_low=float(null.x[0]),common_fnl=float(100*null.x[1]),
                    b_high=float(null.x[2]),chi2=float(2*null.cost))}
