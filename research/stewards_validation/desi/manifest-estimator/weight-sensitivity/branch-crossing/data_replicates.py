"""Measure competing minima when data vary and the covariance stays fixed."""
from collections import Counter
import json

from trace import B, block_diag, load_model, np, population_covariance, value
from joint_gls import solve


def main():
    tables, _, _, windows = load_model()
    design = block_diag(*(t.T for t in tables))
    covariance = population_covariance()
    noise = np.random.default_rng(611315).standard_normal((192, len(design))) @ np.linalg.cholesky(covariance).T
    cases = []
    for injected in (-40, 0, 40):
        mean = value(design, [B, -injected/200, B, injected/200])
        rows, failed_trials, failures = [], [], Counter()
        for trial, perturbation in enumerate(noise):
            try:
                fit = solve(tables, mean+perturbation, covariance, include_competing_minima=True)
            except ValueError as exc:
                failures[str(exc)] += 1
                failed_trials.append(dict(trial=trial, reason=str(exc)))
                continue
            contrast = fit["high"]["fnl"]-fit["low"]["fnl"]
            close = [alt["contrast"] for alt in fit["competing_minima"]["material_competitors"]
                     if alt["delta_chi2"] <= 1]
            rows.append(dict(trial=trial, fitted_contrast=contrast, close_competitors=close,
                             opposite_sign_competitor=any(c*contrast < 0 for c in close)))
        positive = sum(row["fitted_contrast"] > 0 for row in rows)
        correct = sum(row["fitted_contrast"]*injected > 0 for row in rows) if injected else None
        cases.append(dict(injected=injected, planned=len(noise), succeeded=len(rows),
                          failures=dict(failures), failed_trials=failed_trials,
                          positive_best_fit=positive, sign_correct=correct,
                          opposite_sign_competitor=sum(r["opposite_sign_competitor"] for r in rows), rows=rows))
    return dict(seed=611315, trials_per_case=len(noise), windows=windows, results=cases)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, allow_nan=False))
