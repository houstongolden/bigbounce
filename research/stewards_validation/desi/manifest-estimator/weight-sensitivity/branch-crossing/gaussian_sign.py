"""Measure sign information in the archived matched-noise development ensemble."""
import hashlib
import json
from math import erf, sqrt
from pathlib import Path

from trace import B, block_diag, jacobian, load_model, np, population_covariance, solve_triangular, value

HERE = Path(__file__).resolve().parent


def phi(x):
    return (1.0 + erf(x / sqrt(2.0))) / 2.0


def frozen_score(design, factor):
    j = solve_triangular(factor, jacobian(design, [B, 0, B, 0]), lower=True)
    nuisance = np.column_stack((j[:, 0], j[:, 2], j[:, 1] + j[:, 3]))
    q, r = np.linalg.qr(nuisance)
    assert np.min(np.abs(np.diag(r))) > 1e-10
    contrast_derivative = (j[:, 3] - j[:, 1]) / 200
    projected = contrast_derivative - q @ (q.T @ contrast_derivative)
    scale = float(np.linalg.norm(projected))
    score_direction = projected / scale
    np.testing.assert_allclose(score_direction @ q, 0, atol=1e-12)
    return score_direction, scale


def run():
    source = (HERE / "data-replicate-results.json").read_bytes()
    receipt = json.loads(source)
    tables, _, _, windows = load_model()
    assert windows == receipt["windows"]
    design = block_diag(*(table.T for table in tables))
    covariance = population_covariance()
    factor = np.linalg.cholesky(covariance)
    n = receipt["trials_per_case"]
    noise = np.random.default_rng(receipt["seed"]).standard_normal((n, len(design))) @ factor.T

    def white(matrix):
        return solve_triangular(factor, matrix, lower=True)

    def parameters(contrast):
        return np.array([B, -contrast / 200, B, contrast / 200])

    means = {contrast: value(design, parameters(contrast)) for contrast in (-40, 0, 40)}
    midpoint = (means[40] + means[-40]) / 2
    separation = white(means[40] - means[-40])
    distance = float(np.linalg.norm(separation))

    score_direction, scale = frozen_score(design, factor)

    precision = np.linalg.solve(covariance, np.eye(len(design)))
    cases = {}
    paired_correct = {label: [] for label in ("oracle", "projected", "nonlinear")}
    max_oracle_difference = 0.0

    for archived in receipt["results"]:
        contrast = archived["injected"]
        sample = means[contrast] + noise
        oracle = white((sample - midpoint).T).T @ separation
        residual_minus, residual_plus = sample - means[-40], sample - means[40]
        dense = (np.einsum("ij,jk,ik->i", residual_minus, precision, residual_minus)
                 - np.einsum("ij,jk,ik->i", residual_plus, precision, residual_plus)) / 2
        np.testing.assert_allclose(oracle, dense, atol=1e-10, rtol=0)
        max_oracle_difference = max(max_oracle_difference, float(np.max(np.abs(oracle - dense))))
        fixed = white((sample - means[0]).T).T @ score_direction
        fitted = np.full(n, np.nan)
        for row in archived["rows"]:
            fitted[row["trial"]] = row["fitted_contrast"]
        assert np.flatnonzero(~np.isfinite(fitted)).tolist() == sorted(row["trial"] for row in archived["failed_trials"])
        counts = {}
        for label, score in (("oracle", oracle), ("projected", fixed), ("nonlinear", fitted)):
            positive = np.isfinite(score) & (score > 0)
            negative = np.isfinite(score) & (score < 0)
            correct = positive if contrast > 0 else negative
            counts[label] = {
                "positive": int(positive.sum()),
                "negative": int(negative.sum()),
                "no_decision": int(n - positive.sum() - negative.sum()),
                "correct": int(correct.sum()) if contrast else None,
            }
            if contrast:
                paired_correct[label].append(correct)
        assert counts["nonlinear"]["positive"] == archived["positive_best_fit"]
        if contrast:
            assert counts["nonlinear"]["correct"] == archived["sign_correct"]
        cases[str(contrast)] = counts

    paired = {}
    nonlinear = np.sum(paired_correct["nonlinear"], axis=0)
    for label in ("oracle", "projected"):
        difference = np.sum(paired_correct[label], axis=0) - nonlinear
        paired[label] = {"wins": int((difference > 0).sum()), "ties": int((difference == 0).sum()),
                         "losses": int((difference < 0).sum()), "extra_correct": int(difference.sum())}
    return {
        "archive_sha256": hashlib.sha256(source).hexdigest(),
        "windows": windows,
        "noise_draws_shared_across_cases": n,
        "endpoint_mahalanobis_distance": distance,
        "oracle_gaussian_success_probability_each_endpoint": phi(distance / 2),
        "projected_gaussian_success_probability": {
            str(contrast): phi(float(np.sign(contrast) * (score_direction @ white(means[contrast] - means[0]))))
            for contrast in (-40, 40)
        },
        "projected_local_signal_to_noise_per_unit_contrast": scale,
        "max_difference_between_oracle_implementations": max_oracle_difference,
        "correct_counts_by_noise_draw_vs_nonlinear": paired,
        "case_decisions": cases,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
