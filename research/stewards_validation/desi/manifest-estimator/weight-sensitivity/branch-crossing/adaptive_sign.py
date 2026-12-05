"""Test a refitted null score under the frozen finite nuisance-grid protocol."""
import argparse
from collections import Counter
from itertools import product
import json
from math import inf, isfinite
from statistics import NormalDist

from scipy.optimize import least_squares

from gaussian_sign import frozen_score
from trace import B, block_diag, jacobian, load_model, np, population_covariance, solve_triangular, value

N = 64
GRID = list(product((-.4, 0, .4), (-.4, 0, .4), (-40, 0, 40)))
NOMINAL_THRESHOLD = NormalDist().inv_cdf(.975)


def null_parameters(z):
    return np.array([z[0], z[1], z[2], z[1]])


def nuisance_columns(derivative):
    return np.column_stack((derivative[:, 0], derivative[:, 1] + derivative[:, 3], derivative[:, 2]))


def adaptive_score(design, data, *, check=False):
    def residual(z):
        return value(design, null_parameters(z)) - data

    def derivative(z):
        return nuisance_columns(jacobian(design, null_parameters(z)))

    fitted = [
        least_squares(residual, [B, seed, B], jac=derivative, bounds=([1, -10, 1], [5, 10, 5]),
                      xtol=1e-12, ftol=1e-12, gtol=1e-12)
        for seed in (-1, 0, 1)
    ]
    best = min(fitted, key=lambda fit: fit.cost)
    if not all(fit.success for fit in fitted):
        return None, "null multistart failed"
    if np.any(best.active_mask):
        return None, "null optimum at parameter bound"
    theta = null_parameters(best.x)
    design_jac = jacobian(design, theta)
    nuisance = nuisance_columns(design_jac)
    q, r = np.linalg.qr(nuisance)
    if min(abs(r.diagonal())) < 1e-10:
        return None, "nuisance rank deficient"
    contrast = (design_jac[:, 3] - design_jac[:, 1]) / 200
    projected = contrast - q @ (q.T @ contrast)
    scale = np.linalg.norm(projected)
    if scale < 1e-10:
        return None, "contrast rank deficient"
    residual_vector = -best.fun
    score = float(residual_vector @ projected / scale)
    if not isfinite(score):
        return None, "nonfinite adaptive score"
    if check:
        epsilon = 1e-4
        step = epsilon * np.array([0., -1., 0., 1.]) / 200
        losses = [np.sum((value(design, theta + sign * step) - data)**2) / 2 for sign in (-1, 1)]
        finite_difference = -(losses[1] - losses[0]) / (2 * epsilon * scale)
        np.testing.assert_allclose(score, finite_difference, atol=2e-5, rtol=0)
        np.testing.assert_allclose(q.T @ residual_vector, 0, atol=1e-4, rtol=0)
    return score, None


def cell_records(design, cells, draws, injections, *, check_nominal=False):
    for low_shift, high_shift, common in cells:
        for contrast in injections:
            parameters = [B + low_shift, (common - contrast / 2) / 100,
                          B + high_shift, (common + contrast / 2) / 100]
            mean = value(design, parameters)
            data = draws + mean
            checked_cell = check_nominal and (low_shift, high_shift, common, contrast) == (0, 0, 0, 0)
            results = [adaptive_score(design, row, check=checked_cell and i == 0)
                       for i, row in enumerate(data)]
            yield (low_shift, high_shift, common, contrast), data, results


def cutoff(results, failure_evidence):
    return sorted((abs(score) if score is not None else failure_evidence for score, _ in results), reverse=True)[2]


def count_calls(results, threshold, injection):
    positive = negative = 0
    for score, _ in results:
        if score is not None:
            positive += int(score > threshold)
            negative += int(score < -threshold)
    return {
        "positive": positive, "negative": negative, "no_call": N - positive - negative,
        "correct": None if not injection else positive if injection > 0 else negative,
        "wrong": None if not injection else negative if injection > 0 else positive,
    }


def run(*, calibration_seed, evaluation_seed, failure_evidence):
    tables, _, _, windows = load_model()
    basis = block_diag(*(table.T for table in tables))
    covariance = population_covariance()
    factor = np.linalg.cholesky(covariance)
    expanded = solve_triangular(factor, basis, lower=True)
    fixed, _ = frozen_score(basis, factor)
    reference = value(expanded, [B, 0, B, 0])

    # The model lies in ten variable directions. The perpendicular residual is
    # constant in a fit and has zero dot product with the adaptive derivative.
    variable = expanded[:, [0, 1, 2, 3, 4, 6, 7, 8, 9, 10]]
    q, r = np.linalg.qr(variable)
    assert min(abs(r.diagonal())) > 1e-8
    reduced_design = q.T @ expanded
    np.testing.assert_allclose(variable, q @ (q.T @ variable), atol=1e-11, rtol=0)

    train = np.random.default_rng(calibration_seed).standard_normal((N, len(basis)))
    evaluate = np.random.default_rng(evaluation_seed).standard_normal((N, len(basis)))
    for sample in evaluate[:3]:
        full_score, full_failure = adaptive_score(expanded, sample + reference)
        compressed_score, compressed_failure = adaptive_score(reduced_design, (sample + reference) @ q)
        assert full_failure == compressed_failure
        if full_score is not None:
            np.testing.assert_allclose(full_score, compressed_score, atol=1e-5, rtol=0)
    calibration = {
        key[:3]: {
            "cutoff": cutoff(results, failure_evidence), "failures": dict(Counter(why for _, why in results if why)),
        }
        for key, _, results in cell_records(reduced_design, GRID, train @ q, [0], check_nominal=True)
    }
    nominal = calibration[(0, 0, 0)]["cutoff"]
    worst = max(row["cutoff"] for row in calibration.values())
    thresholds = {"normal": NOMINAL_THRESHOLD, "nominal_rank": nominal, "grid_rank": worst}

    cells = []
    for key, data, results in cell_records(reduced_design, GRID, evaluate @ q, [-40, 0, 40]):
        low, high, common, contrast = key
        shift = data - q.T @ reference
        fixed_scores = shift @ (q.T @ fixed)
        cells.append({
            "low_bias_shift": low, "high_bias_shift": high, "common_fnl": common,
            "injection": contrast, "failures": dict(Counter(why for _, why in results if why)),
            "fixed_unthresholded": count_calls(zip(fixed_scores, [None] * N), 0, contrast),
            "adaptive_unthresholded": count_calls(results, 0, contrast),
            "adaptive_calibrated": {method: count_calls(results, threshold, contrast)
                                    for method, threshold in thresholds.items()},
        })
    return {
        "windows": windows, "calibration_trials_per_cell": N, "evaluation_trials_per_cell": N,
        "thresholds": {method: value if isfinite(value) else None for method, value in thresholds.items()},
        "rank_cutoff_null_probability_bound": 3 / 65,
        "calibration": [
            dict(nuisance=key, cutoff=row["cutoff"] if isfinite(row["cutoff"]) else None, failures=row["failures"])
            for key, row in calibration.items()
        ],
        "evaluation": cells,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibrate-no-call", action="store_true",
                        help="Repeat the experiment on the separate, frozen no-call seeds")
    if parser.parse_args().calibrate_no_call:
        result = run(calibration_seed=925871, evaluation_seed=448211, failure_evidence=0.0)
    else:
        result = run(calibration_seed=334783, evaluation_seed=613977, failure_evidence=inf)
    print(json.dumps(result, indent=2, allow_nan=False))
