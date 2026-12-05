"""Continue competing DESI mock-1 minima across synthetic covariance paths."""
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import block_diag, solve_triangular, toeplitz
from scipy.optimize import brentq, least_squares, minimize

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from experiment import load_model

from compress_model import B
from nonlinear_coverage import jacobian, value

LOWER = [1, -10, 1, -10]
UPPER = [5, 10, 5, 10]
SEEDS = [[B, a, B, b] for a, b in product((-1, 0, 1), repeat=2)]
GRID = np.linspace(0, 1, 41)


def contrast(x):
    return float(100*(x[3] - x[1]))


class Fit:
    def __init__(self, basis, powers, covariance):
        factor = np.linalg.cholesky(covariance)
        self.matrix = solve_triangular(factor, basis, lower=True)
        self.data = solve_triangular(factor, powers, lower=True)

    def residual(self, x):
        return value(self.matrix, x) - self.data

    def jacobian(self, x):
        return jacobian(self.matrix, x)

    def solve(self, seed):
        fit = least_squares(self.residual, seed, jac=self.jacobian, bounds=(LOWER, UPPER),
                            xtol=1e-12, ftol=1e-12, gtol=1e-12)
        if not fit.success or np.any(fit.active_mask):
            raise RuntimeError("could not continue interior fit")
        return fit.x, float(2*fit.cost)

    def multistart(self):
        return min((self.solve(seed) for seed in SEEDS), key=lambda pair: pair[1])

    def curvature(self, x):
        def gradient(q):
            return self.jacobian(q).T @ self.residual(q)
        offsets = 1e-5*np.eye(4)
        matrix = np.column_stack([(gradient(x+d)-gradient(x-d))/(2e-5) for d in offsets])
        return float(np.linalg.eigvalsh((matrix+matrix.T)/2)[0])


def trace(basis, powers, population, sample):
    def fit_at(t):
        return Fit(basis, powers, (1-t)*population+t*sample)

    problems = [fit_at(t) for t in GRID]
    multi = [p.multistart() for p in problems]

    def continuation(order, seed):
        out = []
        for index in order:
            seed, cost = problems[index].solve(seed)
            out.append((seed, cost))
        return out

    forward = continuation(range(len(GRID)), multi[0][0])
    backward = continuation(reversed(range(len(GRID))), multi[-1][0])[::-1]
    best = [min((a, b, m), key=lambda pair: pair[1]) for a, b, m in zip(forward, backward, multi)]
    rows = []
    for t, p, a, b, m, w in zip(GRID, problems, forward, backward, multi, best):
        rows.append(dict(fraction=float(t), forward=contrast(a[0]), backward=contrast(b[0]),
                         gap=a[1]-b[1], curvature=[p.curvature(a[0]), p.curvature(b[0])],
                         winner=contrast(w[0]), canonical=contrast(m[0]), winner_chi2=w[1]))
    crossings = []
    for i, (left, right) in enumerate(zip(rows, rows[1:])):
        if left["gap"]*right["gap"] >= 0 or any(
            abs(d["forward"]-d["backward"]) <= 1 or min(d["curvature"]) <= 0 for d in (left, right)
        ):
            continue

        def at(t):
            p = fit_at(t)
            a, b = p.solve(forward[i][0]), p.solve(backward[i][0])
            assert abs(contrast(a[0])-contrast(b[0])) > 1
            assert min(p.curvature(a[0]), p.curvature(b[0])) > 0
            return a, b

        def gap(t):
            a, b = at(t)
            return a[1]-b[1]

        t = brentq(gap, left["fraction"], right["fraction"], xtol=1e-9)
        a, b = at(t)
        found = fit_at(t).multistart()
        np.testing.assert_allclose(found[1], min(a[1], b[1]), atol=1e-7, rtol=0)
        covariance = (1-t)*population+t*sample
        precision = np.linalg.solve(covariance, np.eye(len(powers)))

        def objective(x):
            error = value(basis, x)-powers
            return error @ precision @ error

        verified = []
        for solution in (a, b):
            check = minimize(objective, solution[0], method="Powell", bounds=list(zip(LOWER, UPPER)),
                             options={"ftol":1e-13,"xtol":1e-11})
            assert check.success
            np.testing.assert_allclose(check.fun, solution[1], atol=1e-8, rtol=0)
            np.testing.assert_allclose(contrast(check.x), contrast(solution[0]), atol=2e-4, rtol=0)
            verified.append(dict(contrast=contrast(check.x), chi2=float(check.fun)))
        crossings.append(dict(fraction=t, solutions=[contrast(a[0]), contrast(b[0])],
                              curvature=[fit_at(t).curvature(a[0]), fit_at(t).curvature(b[0])],
                              chi2_gap=gap(t), left=left["fraction"], right=right["fraction"],
                              dense_powell=verified))
    return dict(path=rows, crossings=crossings, max_adjacent_winner_change=max(
        abs(a["winner"]-b["winner"]) for a, b in zip(rows, rows[1:])
    ))


def population_covariance():
    corr = toeplitz(.55**np.arange(9))
    for r in (-.15, .20, .45):
        corr = np.kron([[1, r], [r, 1]], corr)
    sigmas = 1e4*np.tile(np.linspace(1.6, .9, 9), 8)
    return corr*np.outer(sigmas, sigmas)


def ensemble_covariances():
    population = population_covariance()
    factor = np.linalg.cholesky(population)
    streams = np.random.SeedSequence(20261205).spawn(192)
    for child in streams:
        training = np.random.default_rng(child).normal(size=(768, 72)) @ factor.T
        yield population, np.cov(training[:384], rowvar=False)


def main():
    tables, powers, _, windows = load_model()
    basis = block_diag(*(tab.T for tab in tables))
    archive = json.loads((ROOT/"optimizer-check.json").read_text())
    results = []
    covariances = list(ensemble_covariances())
    for record in archive:
        index = record["stream"]
        population, covariance = covariances[index]
        result = trace(basis, powers, population, covariance)
        np.testing.assert_allclose(result["path"][-1]["winner"], record["independent_contrast"], atol=2e-4, rtol=0)
        results.append(dict(stream=index, **result))
    return dict(windows=windows, results=results)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, allow_nan=False))
