"""Evaluate the frozen sign score on a fixed grid of simulated nuisance shifts."""
from collections import Counter
from itertools import product
import json

from gaussian_sign import frozen_score, phi
from trace import B, block_diag, load_model, np, population_covariance, solve_triangular, value
from compress_model import P
from joint_gls import solve


def control_signal(tables, low, high, low_fnl, high_fnl):
    def regional(table, bias, fnl):
        coupling = fnl * (bias - P)
        return (bias**2 * table[0] + bias * coupling * table[1] + coupling**2 * table[2]
                + bias * table[3] + coupling * table[4] + table[5])
    return np.r_[regional(tables[0], low, low_fnl), regional(tables[1], high, high_fnl)]


def run():
    tables, _, _, windows = load_model()
    design = block_diag(*(table.T for table in tables))
    covariance = population_covariance()
    factor = np.linalg.cholesky(covariance)
    direction, scale = frozen_score(design, factor)
    reference = value(design, [B, 0, B, 0])
    raw_score = np.linalg.solve(factor.T, direction)
    np.testing.assert_allclose(raw_score @ covariance @ raw_score, 1, atol=1e-12, rtol=0)
    np.testing.assert_allclose(control_signal(tables, B, B, 0, 0), reference, rtol=1e-12, atol=1e-8)

    n_score, n_compare = 8192, 64
    score_seed, compare_seed = 775931, 992087
    score_noise = np.random.default_rng(score_seed).standard_normal((n_score, len(design))) @ factor.T
    compare_noise = np.random.default_rng(compare_seed).standard_normal((n_compare, len(design))) @ factor.T
    cells = []
    max_prob_error = max_mean_error = 0.0
    for dlow, dhigh, average in product((-.4, 0, .4), (-.4, 0, .4), (-40, 0, 40)):
        low, high = B + dlow, B + dhigh
        endpoints = {}
        compare = average == dlow == dhigh == 0 or all((dlow, dhigh, average))
        for amplitude in (-40, 0, 40):
            fnl_low = average - amplitude / 2
            fnl_high = average + amplitude / 2
            mean = value(design, [low, fnl_low / 100, high, fnl_high / 100])
            score_mean = float(direction @ solve_triangular(factor, mean - reference, lower=True))
            check = float(raw_score @ (control_signal(tables, low, high, fnl_low, fnl_high) - reference))
            max_mean_error = max(max_mean_error, abs(check - score_mean))
            expected_positive = phi(score_mean)
            observed_positive = int(np.count_nonzero((mean + score_noise - reference) @ raw_score > 0))
            max_prob_error = max(max_prob_error, abs(observed_positive / n_score - expected_positive))
            entry = {
                "score_mean": score_mean, "positive_probability": expected_positive,
                "correct_probability": None if amplitude == 0 else phi(np.sign(amplitude) * score_mean),
                "fresh_positive": observed_positive,
            }
            if compare and amplitude:
                outcomes = Counter()
                failures = Counter()
                for perturbation in compare_noise:
                    observation = mean + perturbation
                    projected_correct = bool((observation - reference) @ raw_score * amplitude > 0)
                    try:
                        fit = solve(tables, observation, covariance)
                    except ValueError as error:
                        failures[str(error)] += 1
                        outcomes["projected_only" if projected_correct else "neither"] += 1
                        continue
                    difference = fit["high"]["fnl"] - fit["low"]["fnl"]
                    correct = difference * amplitude > 0
                    outcomes["both" if projected_correct and correct else "projected_only" if projected_correct
                             else "nonlinear_only" if correct else "neither"] += 1
                assert sum(outcomes.values()) == n_compare
                entry["comparison"] = {
                    "projected_correct": outcomes["both"] + outcomes["projected_only"],
                    "nonlinear_correct": outcomes["both"] + outcomes["nonlinear_only"],
                    "paired_counts": dict(outcomes),
                    "nonlinear_failures": dict(failures),
                }
            endpoints[str(amplitude)] = entry
        cells.append(dict(low_bias_shift=dlow, high_bias_shift=dhigh, common_fnl=average, endpoints=endpoints))
    assert max_mean_error < 1e-10 and max_prob_error < .025
    return {
        "window_sha256": windows, "reference_bias": B, "score_sensitivity_at_origin": scale,
        "score_seed": score_seed, "score_trials_per_cell": n_score,
        "comparison_seed": compare_seed, "comparison_trials_per_cell": n_compare,
        "max_absolute_probability_check_error": max_prob_error,
        "max_absolute_independent_score_mean_error": max_mean_error,
        "passing_cells": sum(
            cell["endpoints"]["-40"]["correct_probability"] >= .60
            and cell["endpoints"]["40"]["correct_probability"] >= .60
            and .35 <= cell["endpoints"]["0"]["positive_probability"] <= .65
            for cell in cells
        ),
        "cells": cells,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
