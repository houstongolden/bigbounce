"""Synthetic split, in-sample, and symmetric residual rank tests."""
import argparse
import json
import math
from pathlib import Path

import numpy as np

METHODS = ("split", "naive", "symmetric")
SHIFTS = (0.0, 1.0, 2.5, 4.0)
TRIALS = 6000
BATCH_SIZE = 150


def residuals(design, outcome, fit_rows):
    fit_design = design[:, :fit_rows]
    q, r = np.linalg.qr(fit_design, mode="reduced")
    coefficients = np.linalg.solve(r, (q.swapaxes(1, 2) @ outcome[:, :fit_rows, None]))
    return outcome - (design @ coefficients)[:, :, 0]


def leave_one_out(q, outcome):
    internal_residuals = outcome - (q @ (q.swapaxes(1, 2) @ outcome[:, :, None]))[:, :, 0]
    leverage = np.sum(q * q, axis=2)
    return internal_residuals / (1 - leverage)


def rank(scores):
    absolute = np.abs(scores)
    count = 1 + np.count_nonzero(absolute[:, :-1] >= absolute[:, -1:], axis=1)
    return count / absolute.shape[1]


def checks():
    generator = np.random.default_rng(612050)
    x = generator.normal(size=(100, 8))
    design = np.column_stack((np.ones(100), x))
    y = generator.normal(size=100)
    q = np.linalg.qr(design, mode="reduced")[0]
    fast = leave_one_out(q[None], y[None])[0]
    direct = []
    for idx in range(y.size):
        train = np.arange(y.size) != idx
        coef = np.linalg.lstsq(design[train], y[train], rcond=None)[0]
        direct.append(y[idx] - design[idx] @ coef)
    max_error = float(np.max(np.abs(fast - direct)))
    assert max_error < 1e-12
    permutation = generator.permutation(y.size)
    reordered = np.linalg.qr(design[permutation], mode="reduced")[0]
    measured = leave_one_out(reordered[None], y[None, permutation])[0]
    assert np.allclose(measured, fast[permutation], atol=1e-12, rtol=0)
    assert rank(np.ones((1, 100))).item() == 1
    return {"max_absolute_loo_refit_diff": max_error, "permutation_invariance": True,
            "all_ties_rank_p": 1.0}


def estimate(count):
    fraction = count / TRIALS
    z = 1.95996398454
    denominator = 1 + z * z / TRIALS
    center = (fraction + z * z / (2 * TRIALS)) / denominator
    half = z * math.sqrt((fraction * (1 - fraction) + z * z / (4 * TRIALS)) / TRIALS) / denominator
    return {"count": int(count), "fraction": fraction, "wilson95": [center - half, center + half]}


def benchmark(dimension, family, seed):
    generator = np.random.default_rng(seed)
    rejects = np.empty((len(SHIFTS), len(METHODS), TRIALS), dtype=bool)
    for start in range(0, TRIALS, BATCH_SIZE):
        x = generator.normal(size=(BATCH_SIZE, 100, dimension))
        design = np.concatenate((np.ones((BATCH_SIZE, 100, 1)), x), axis=2)
        if family == "gaussian":
            error = generator.normal(size=(BATCH_SIZE, 100))
        else:
            scale = (1 + .5 * np.abs(x[:, :, 0])) / math.sqrt(1.25 + math.sqrt(2 / math.pi))
            error = generator.standard_t(5, size=(BATCH_SIZE, 100)) * math.sqrt(3 / 5) * scale
        outcome = x.sum(axis=2) / math.sqrt(dimension) + error
        q = np.linalg.qr(design, mode="reduced")[0]
        split = residuals(design, outcome, 60)[:, 60:]
        naive = residuals(design, outcome, 99)
        for idx, shift in enumerate(SHIFTS):
            shifted = outcome.copy()
            shifted[:, -1] += shift
            symmetric_scores = leave_one_out(q, shifted)
            for column, internal in enumerate((split, naive)):
                perturbed = internal.copy()
                perturbed[:, -1] += shift
                rejects[idx, column, start:start + BATCH_SIZE] = rank(perturbed) <= .05
            rejects[idx, 2, start:start + BATCH_SIZE] = rank(symmetric_scores) <= .05
    results = []
    for idx, shift in enumerate(SHIFTS):
        flags = rejects[idx]
        difference = flags[2].astype(float) - flags[0]
        results.append({
            "shift": shift,
            "methods": {name: estimate(flags[i].sum()) for i, name in enumerate(METHODS)},
            "symmetric_minus_split": float(difference.mean()),
            "paired_mc_standard_error": float(difference.std(ddof=1) / math.sqrt(TRIALS)),
        })
    return {"dimension": dimension, "family": family, "seed": seed, "results": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    cases = [(d, f) for d in (12, 48) for f in ("gaussian", "heteroskedastic_t5")]
    report = {"scope": "synthetic, no DESI outcomes", "trials_per_case": TRIALS, "checks": checks(),
              "cases": [benchmark(d, f, 612051 + idx) for idx, (d, f) in enumerate(cases)]}
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    for case in report["cases"]:
        null = case["results"][0]["methods"]
        signal = case["results"][2]["methods"]
        print(case["dimension"], case["family"],
              "null", [null[method]["fraction"] for method in METHODS],
              "shift 2.5", [signal[method]["fraction"] for method in METHODS])


if __name__ == "__main__":
    main()
