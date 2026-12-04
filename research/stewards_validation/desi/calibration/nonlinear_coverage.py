"""Run single-threaded in the fit-dev Python environment. Writes results next to this file."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np
from scipy.linalg import block_diag, cholesky, solve_triangular, toeplitz
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'fit-dev'))
from matched_response import P, background, forward_basis, kernel

RETRIED_STARTS = 0
N = 384
SEED = 104729
CUTS = [1., 3.841458820694124]
LOWER = np.array([1.65, -15., 1.65, -15.])
UPPER = np.array([4.5, 15., 4.5, 15.])


def templates():
    path = HERE / 'mock1-compression.npz'
    with np.load(path) as f:
        operator = f['project_correlated_example']
    corr = toeplitz(.65**np.arange(9))
    for rho in (-.20, .12, .35):
        corr = np.kron([[1., rho], [rho, 1.]], corr)
    sigma = np.tile(np.repeat([1., 1.4], 9) * np.tile(np.linspace(2.5, .8, 9), 2), 4) * 1e4
    np.testing.assert_allclose(operator @ (corr*np.outer(sigma,sigma)) @ operator.T, np.eye(10), atol=4e-12)
    rate = background()[1]
    halves, hashes = [], {}
    for side in ('low', 'high'):
        caps = []
        for cap in ('NGC', 'SGC'):
            name = 'window-mock1-' + cap + '-' + side
            window, grid, _, hashes[name] = kernel(name)
            caps.append(forward_basis(grid, window, rate))
        halves.append(np.concatenate(caps, axis=1).T)
    return operator @ block_diag(*halves), hashes, hashlib.sha256(path.read_bytes()).hexdigest()


def coefficients(b, f):
    # f is expressed in hundreds to keep solver parameter scales comparable.
    u = 100*f*(b-P)
    du = 100*(b-P)
    return ([b*b, b*u, u*u, b, u, 1.],
            [2*b, u+100*b*f, 200*u*f, 1., 100*f, 0.],
            [0., b*du, 2*u*du, 0., du, 0.])


def value(matrix, x):
    low, high = coefficients(*x[:2]), coefficients(*x[2:])
    return matrix @ np.array(low[0]+high[0])


def jacobian(matrix, x):
    low, high = coefficients(*x[:2]), coefficients(*x[2:])
    return np.column_stack((matrix[:,:6]@low[1],matrix[:,:6]@low[2],
                            matrix[:,6:]@high[1],matrix[:,6:]@high[2]))


def profile_fits(matrix, data, delta):
    # Profile under the injected high-minus-low difference, then over the full model.
    def expand(z):
        return [z[0], z[1], z[2], z[1]+delta]
    def jac_fixed(z):
        j = jacobian(matrix, expand(z))
        return np.column_stack((j[:,0], j[:,1]+j[:,3], j[:,2]))
    lo = [LOWER[0], max(LOWER[1],LOWER[3]-delta), LOWER[2]]
    hi = [UPPER[0], min(UPPER[1],UPPER[3]-delta), UPPER[2]]
    def optimize(starts, bounds, fun, jac):
        best = None
        for start in starts:
            fit = least_squares(fun, start, jac=jac, bounds=bounds,
                                ftol=1e-10, xtol=1e-10, gtol=1e-10, max_nfev=500)
            if not fit.success and fit.status == 0:
                global RETRIED_STARTS
                RETRIED_STARTS += 1
                fit = least_squares(fun, fit.x, jac=jac, bounds=bounds, method="dogbox",
                                    x_scale="jac", ftol=1e-10, xtol=1e-10, gtol=1e-10, max_nfev=5000)
            if not fit.success or not np.isfinite(fit.cost):
                raise ArithmeticError(f'Unresolved optimization: {fit.message}')
            if best is None or fit.cost < best.cost:
                best = fit
        return best
    starts = [[2.5,f,2.5] for f in (-3.5,0.,3.5)]
    constrained = optimize(starts, (lo,hi), lambda z:value(matrix,expand(z))-data, jac_fixed)
    full_starts = [[2.5,f,2.5,f] for f in (-3.5,0.,3.5)] + [expand(constrained.x)]
    free = optimize(full_starts,(LOWER,UPPER),lambda x:value(matrix,x)-data,lambda x:jacobian(matrix,x))
    return constrained, free


def profile_statistic(constrained, free):
    test = 2*(constrained.cost-free.cost)
    if test < -1e-7:
        raise ArithmeticError('Constrained solution below unconstrained solution')
    return max(0., test)


def statistic(matrix, data, delta):
    constrained, free = profile_fits(matrix, data, delta)
    return profile_statistic(constrained, free), bool(np.any(constrained.active_mask)), bool(np.any(free.active_mask))


def wilson(k,n):
    z = 1.959963984540054
    p = k/n
    center = (p + z*z/(2*n))/(1 + z*z/n)
    half = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n))/(1+z*z/n)
    return [center-half,center+half]


def main():
    start = time.monotonic()
    matrix, windows, digest = templates()
    rng = np.random.default_rng(SEED)
    rows = []
    for contrast in (0,120):
        mean = value(matrix, [2.3,-contrast/200.,2.6,contrast/200.])
        for index in range(N):
            y = mean + rng.standard_normal(10)
            sample = rng.standard_normal((401,10))
            cov = np.cov(sample,rowvar=False,ddof=1)
            transform = np.sqrt(389/400)*solve_triangular(cholesky(cov,lower=True),np.eye(10),lower=True)
            for name, A, data in [('known',matrix,y),('trained401',transform@matrix,transform@y)]:
                stat, cb, fb = statistic(A,data,contrast/100.)
                rows.append([contrast,index,name,stat,int(cb),int(fb)])
                if name=='known':
                    rows.append([contrast,index,'half_noise_control',4*stat,int(cb),int(fb)])
    summary = []
    for contrast in (0,120):
        for metric in ('known','trained401','half_noise_control'):
            subset = [r for r in rows if r[0]==contrast and r[2]==metric]
            assert len(subset)==N
            coverage = []
            for threshold in CUTS:
                k = int(sum(r[3]<=threshold for r in subset))
                coverage.append(dict(threshold=threshold,covered=k,denominator=N,fraction=k/N,wilson95=wilson(k,N)))
            summary.append(dict(contrast=contrast,metric=metric,coverage=coverage,
                                constrained_boundary_hits=sum(r[4] for r in subset),free_boundary_hits=sum(r[5] for r in subset)))
    with (HERE/'nonlinear-coverage-trials.csv').open('w',newline='') as file:
        writer=csv.writer(file,lineterminator='\n')
        writer.writerow(['injected_contrast','trial','metric','delta_chi2','constrained_boundary','free_boundary'])
        writer.writerows(rows)
    out=dict(protocol_commit='90082eaa4c73f5ef57e625eeb8ae50fd3b844368',seed=SEED,
             trials_per_injection=N, elapsed_seconds=time.monotonic()-start,failed_trials=0, retried_optimizer_starts=RETRIED_STARTS,
             operator_sha256=digest,window_sha256=windows,summary=summary)
    (HERE/'nonlinear-coverage-results.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__ == '__main__':
    main()
