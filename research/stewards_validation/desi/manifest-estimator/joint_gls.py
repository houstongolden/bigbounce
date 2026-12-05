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


def competing_minima(model, data, fits, best):
    """Summarize separated local minima reached by the existing starts."""
    def gradient(x):
        return jacobian(model,x).T @ (value(model,x)-data)

    def curvature(x):
        offsets = 1e-5*np.eye(4)
        hessian = np.column_stack([(gradient(x+d)-gradient(x-d))/(2e-5) for d in offsets])
        return float(np.linalg.eigvalsh((hessian+hessian.T)/2)[0])

    def contrast(fit):
        return float(100*(fit.x[3]-fit.x[1]))

    distinct = []
    best_curvature = curvature(best.x)
    for fit in sorted(fits,key=lambda result:result.cost):
        if np.any(fit.active_mask) or any(np.max(np.abs(fit.x-old.x)) <= .001 for old,_ in distinct):
            continue
        minimum_curvature = curvature(fit.x)
        if minimum_curvature > 0:
            distinct.append((fit,minimum_curvature))
    alternatives = [dict(contrast=contrast(fit),delta_chi2=float(2*(fit.cost-best.cost)),
                         min_curvature=minimum_curvature)
                    for fit,minimum_curvature in distinct if abs(contrast(fit)-contrast(best)) >= 1]
    return dict(winner_min_curvature=best_curvature, interior_minima=len(distinct),
                material_competitors=alternatives)


def solve(bases, target, covariance, *, include_competing_minima=False):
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
    fit = {side:dict(b=float(best.x[2*i]),fnl=float(100*best.x[2*i+1]))
            for i,side in enumerate(("low","high"))} | {"joint_chi2":float(2*best.cost),
                "zero_contrast_profile":dict(b_low=float(null.x[0]),common_fnl=float(100*null.x[1]),
                    b_high=float(null.x[2]),chi2=float(2*null.cost))}
    if include_competing_minima:
        fit["competing_minima"] = competing_minima(model,data,results,best)
    return fit
