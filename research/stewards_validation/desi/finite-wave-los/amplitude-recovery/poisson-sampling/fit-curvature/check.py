"""Follow the original joint fit along the observed counting perturbation."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from fit import estimate


def regional_path(train, smooth, noisy):
    start, end = (estimate(train, data) for data in (smooth, noisy))
    assert np.max(abs(start)) < 200 - 1e-7
    sd = train[:, 0].std(axis=0, ddof=1)
    a, b, c = train.mean(axis=0) / sd
    residual0 = a - smooth / sd
    direction = (noisy - smooth) / sd
    x = start[:, None] / 100
    slope = b + 2*x*c
    curvature = (slope**2).sum(axis=1) + 2*((residual0 + b*x + c*x**2)@c)
    assert np.all(curvature > 0)
    change = 100 * (direction*slope).sum(axis=1) / curvature
    eps = 1e-5
    shifts = [estimate(train,smooth + t*(noisy-smooth)) for t in (-eps,eps)]
    check = (shifts[1]-shifts[0])/(2*eps)
    np.testing.assert_allclose(change, check, rtol=1e-6, atol=2e-7)

    # At the unique possible interior equal-depth tie, the quartic is even about m.
    A = c@c
    m = -(b@c)/(2*A)
    vm = b + 2*m*c
    rm = residual0 + m*b + m*m*c
    ties = []
    for i, (v, r) in enumerate(zip(direction, rm)):
        rate = v@vm
        if abs(rate) < 1e-14:
            continue
        t = (r@vm)/rate
        if not 0 < t < 1:
            continue
        half_second = vm@vm + 2*(r-t*v)@c
        if half_second >= 0:
            continue
        span = np.sqrt(-half_second/(2*A))
        if m-span <= -2 or m+span >= 2:
            continue
        dt = min(1e-7,t/2,(1-t)/2)
        nearby = smooth[i] + np.array([t-dt,t+dt])[:,None]*(noisy[i]-smooth[i])
        actual = estimate(train,nearby)/100
        np.testing.assert_allclose(sorted(actual),[m-span,m+span],atol=2e-5,rtol=0)
        ties.append(dict(phase_index=i,path_fraction=float(t),jump_in_f=float(200*span)))
    return start,end,start+change,ties,float(max(abs(change-check)))


def rms(x):
    return float(np.sqrt(np.mean(x**2)))


def run():
    record = np.load(HERE.parent/'draws.npz',allow_pickle=False)
    phases = record['seeds']
    np.testing.assert_array_equal(phases, np.arange(472000,472032))
    names = list(record['names'])
    train = np.load(HERE.parents[1]/'powers.npz',allow_pickle=False)['coeff'][:64]
    obs = record['observations'][:,:,:,0].reshape(len(names),len(phases),2,18)
    estimates = record['estimates'][:,:,:,0]
    base = names.index('clipped')
    bootstrap = np.random.default_rng(80621).integers(len(phases),size=(4000,len(phases)))
    result = {}
    for label in ['cross_1','cross_0.1']:
        target = names.index(label)
        paths = [regional_path(train[:,r,0].reshape(64,3,18),obs[base,:,r],obs[target,:,r])
                 for r in range(2)]
        start,end,pred = [np.column_stack([path[j] for path in paths]) for j in range(3)]
        np.testing.assert_allclose(start,estimates[base],atol=1e-9,rtol=0)
        np.testing.assert_allclose(end,estimates[target],atol=1e-9,rtol=0)
        contrast = lambda v: v[:,1]-v[:,0]
        hits = abs(end)>=200-1e-8
        row = dict(realized_change_rms=rms(contrast(end-start)),bound_hits=int(hits.sum()),
                   max_derivative_check_error=max(p[4] for p in paths),interior_ties=[])
        for r,path in enumerate(paths):
            for tie in path[3]:
                row['interior_ties'].append(dict(region=['low','high'][r],seed=int(phases[tie['phase_index']]),
                                                 path_fraction=tie['path_fraction'],jump_in_f=tie['jump_in_f']))
        for name,estimate1 in [('tangent',pred),('clipped_tangent',np.clip(pred,-200,200))]:
            err = estimate1-end
            diff = contrast(err)
            interval = np.percentile(np.sqrt(np.mean(diff[bootstrap]**2,axis=1)),[2.5,97.5])
            row[name] = dict(contrast_error_rms=rms(diff),paired_bootstrap=interval.tolist(),
                             mean_predicted_contrast_change=float(contrast(estimate1-start).mean()),
                             mean_actual_contrast_change=float(contrast(end-start).mean()),
                             regional_rms_at_bound=rms(err[hits]) if hits.any() else None,
                             regional_rms_interior=rms(err[~hits]),predicted_hits=int((abs(estimate1)>=200-1e-8).sum()))
        result[label] = row
    return result


if __name__ == '__main__':
    result = run()
    (HERE/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(result,indent=2))
