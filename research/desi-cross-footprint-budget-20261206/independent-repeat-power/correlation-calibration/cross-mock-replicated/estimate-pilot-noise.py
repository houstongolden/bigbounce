"""Check a replicated cross-mock design without reading any new mocks."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import f

PARENT_HASH = "9d20b60123b2b7a66382773c6735ae923b0b39a2d006885b48ef6467f96174e3"
MOCKS = 8
REPEATS = 2
BANKS = 10
DRAWS = 200_000
SEED = 2026121344


def test_statistic(contrasts):
    means = contrasts.mean(axis=-1, keepdims=True)
    between = REPEATS * np.sum((means - means.mean(axis=-2, keepdims=True))**2, axis=(-1, -2))
    within = np.sum((contrasts - means)**2, axis=(-1, -2))
    return (between / (MOCKS - 1)) / (within / (MOCKS * (REPEATS - 1)))


def log_sd_ratio_error(generator, rho):
    """Exact bivariate-normal sample error on the log SD ratio."""
    shape = (DRAWS, MOCKS, REPEATS)
    ndf = BANKS - 1
    x = generator.chisquare(ndf, size=shape)
    z = generator.standard_normal(size=shape)
    remainder = generator.chisquare(ndf - 1, size=shape)
    residual_scale = np.sqrt(1 - np.asarray(rho)**2)
    y = (rho * np.sqrt(x) + residual_scale * z)**2 + residual_scale**2 * remainder
    return .5 * (np.log(x) - np.log(y))


def simulation(generator, north_rho, south_rho, tau, cutoff, rescale=False):
    contrast = log_sd_ratio_error(generator, north_rho) - log_sd_ratio_error(generator, south_rho)
    if tau:
        contrast += generator.normal(0, tau, (DRAWS, MOCKS, 1))
    rejected = test_statistic(contrast) > cutoff
    if rescale:
        assert np.array_equal(rejected, test_statistic(np.sqrt(1.5) * contrast) > cutoff)
    return float(np.mean(rejected))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("planning_result", type=Path)
    args = parser.parse_args()
    parent_raw = args.planning_result.read_bytes()
    if hashlib.sha256(parent_raw).hexdigest() != PARENT_HASH:
        raise ValueError("Unexpected parent sizing receipt")
    parent = json.loads(parent_raw)
    north, south = (item["correlation"] for item in parent["caps"])
    model_variance = (2 - north**2 - south**2) / (BANKS - 1)
    dfs = (MOCKS - 1, MOCKS * (REPEATS - 1))
    cutoff = f.ppf(.95, *dfs)
    generator = np.random.default_rng(SEED)
    differing_correlations = np.array([.60]*4 + [.95]*4).reshape(1, MOCKS, 1)
    gaussian_null = simulation(generator, north, south, 0, cutoff, rescale=True)
    gaussian_power = simulation(generator, north, south, .15, cutoff)
    heterogeneous_null = simulation(generator, differing_correlations, differing_correlations, 0, cutoff)
    print(json.dumps({
        "scope": "Analytic Gaussian-contrast model and exact Gaussian paint-bank simulations only",
        "layout": {"mocks": MOCKS, "batches_per_mock": REPEATS, "banks_per_cap_per_batch": BANKS},
        "nominal_alpha": .05,
        "degrees_of_freedom": dfs,
        "cutoff": float(cutoff),
        "delta_variance_per_batch": model_variance,
        "analytic_power_tau_0.15": float(f.sf(cutoff / (1 + REPEATS * .15**2 / model_variance), *dfs)),
        "analytic_tau_at_80_percent_power": float(np.sqrt(
            model_variance / REPEATS * (cutoff / f.ppf(.20, *dfs) - 1)
        )),
        "draws_per_scenario": DRAWS,
        "seed": SEED,
        "gaussian_paint_bank_simulation": {
            "equal_variance_null": gaussian_null,
            "equal_variance_power_tau_0.15": gaussian_power,
            "unequal_variance_null": heterogeneous_null,
            "mixed_within_pair_correlations_for_unequal_variance_null": [.60, .95],
            "common_variance_scale_1.5_rejection_decisions_identical": True,
        },
    }, indent=2))


if __name__ == "__main__":
    main()
