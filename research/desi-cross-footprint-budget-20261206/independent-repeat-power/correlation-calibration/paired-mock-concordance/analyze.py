"""Evaluate disjoint-mock cross-batch signs using released planning inputs."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import binom, binomtest

ALPHA = 0.05
TAU = 0.15
SEED = 2026120911
TRIALS = 30_000

ROOT = Path(__file__).resolve().parent
for line in (ROOT / "inputs.sha256").read_text().splitlines():
    digest, filename = line.split(maxsplit=1)
    assert hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() == digest
spec = importlib.util.spec_from_file_location("finite_variance", ROOT / "finite-paint-variance.py")
moments = importlib.util.module_from_spec(spec)
spec.loader.exec_module(moments)
calibration = json.loads((ROOT / "calibration.json").read_text())
RHO = [item["correlation"] for item in calibration["caps"]]


def threshold(pairs):
    return int(binom.isf(ALPHA, pairs, 0.5)) + 1


def verify_threshold(pairs, critical):
    total = 2**pairs
    upper_count = sum(math.comb(pairs, j) for j in range(critical, pairs + 1))
    assert 20 * upper_count <= total
    if critical:
        assert 20 * (upper_count + math.comb(pairs, critical - 1)) > total


def summarize(pairs, banks):
    critical = threshold(pairs)
    verify_threshold(pairs, critical)
    variance = sum(moments.series_variance(banks, rho) for rho in RHO)
    probability = 0.5 + math.asin(TAU**2 / (TAU**2 + variance)) / math.pi
    return {
        "mocks": 2 * pairs,
        "banks_per_cap_per_batch": banks,
        "total_banks": 8 * pairs * banks,
        "critical_concordant_pairs": critical if critical <= pairs else None,
        "minimum_p": 2.0**(-pairs),
        "null_size": float(binom.sf(critical - 1, pairs, 0.5)),
        "gaussian_planning_power": float(binom.sf(critical - 1, pairs, probability)),
        "gaussian_planning_concordance": probability,
        "batch_variance": variance,
    }


def ratio(rng, draws, banks, rho):
    """Log sample-SD ratio from the 2x2 Bartlett Gaussian decomposition."""
    nu = banks - 1
    left = rng.chisquare(nu, size=draws)
    scale = np.sqrt(1 - rho**2)
    right = (rho * np.sqrt(left) + scale * rng.normal(size=draws))**2 + scale**2 * rng.chisquare(nu - 1, size=draws)
    return 0.5 * np.log(left / right)


def simulate(label, pairs, banks, rng):
    rejections = 0
    total_concordant = 0
    critical = threshold(pairs)
    for start in range(0, TRIALS, 512):
        draws = (min(512, TRIALS - start), pairs, 2, 2)  # trial, pair, member, batch
        if label == "heterogeneous_finite_null":
            rh = np.array([0.6, 0.95])[None, None, :, None]
            contrast = ratio(rng, draws, banks, rh) - ratio(rng, draws, banks, np.flip(rh, axis=2))
        elif label == "unequal_finite_null":
            rh = np.array([0.6, 0.95])[None, None, :, None]
            contrast = ratio(rng, draws, banks, rh) - ratio(rng, draws, banks, RHO[1])
        elif label == "symmetric_t5_null":
            contrast = rng.standard_t(5, size=draws) * np.array([0.2, 0.8])[None, None, :, None]
        elif label == "asymmetric_mean_zero_null":
            contrast = 0.1 * rng.normal(size=draws)
            left = contrast[:, :, 0, :]
            left += np.where(rng.random(size=left.shape) < 0.05, 19, -1)
        else:
            contrast = ratio(rng, draws, banks, RHO[0]) - ratio(rng, draws, banks, RHO[1])
            contrast += TAU * rng.normal(size=draws[:-1] + (1,))
        diff = contrast[:, :, 0, :] - contrast[:, :, 1, :]
        assert not np.any(diff == 0)
        concordant = np.sum((diff[:, :, 0] > 0) == (diff[:, :, 1] > 0), axis=1)
        rejections += int(np.sum(concordant >= critical))
        total_concordant += int(np.sum(concordant))
    interval = binomtest(rejections, TRIALS).proportion_ci(method="wilson")
    return {
        "trials": TRIALS,
        "rejections": rejections,
        "rejection_fraction": rejections / TRIALS,
        "wilson_95": [interval.low, interval.high],
        "concordance_fraction": total_concordant / (TRIALS * pairs),
    }


def main():
    pairs = np.arange(4, 1025)
    cutoff = binom.isf(ALPHA, pairs, 0.5)
    best = []
    for banks in range(5, 81):
        variance = sum(moments.series_variance(banks, rho) for rho in RHO)
        probability = 0.5 + math.asin(TAU**2 / (TAU**2 + variance)) / math.pi
        passing = np.flatnonzero(binom.sf(cutoff, pairs, probability) >= 0.8)
        if passing.size:
            pair_count = int(pairs[passing[0]])
            best.append((8 * pair_count * banks, pair_count, banks))
    _, pair_count, banks = min(best)
    rng = np.random.default_rng(SEED)
    cases = {
        "eight_mocks_ten_banks": summarize(4, 10),
        "ten_mocks_ten_banks": summarize(5, 10),
        "ten_mocks_eight_banks": summarize(5, 8),
        "sixteen_mocks_ten_banks": summarize(8, 10),
        "least_banks_in_planning_grid": summarize(pair_count, banks),
    }
    simulations = {
        label: simulate(label, 8, 10, rng) for label in (
            "heterogeneous_finite_null", "symmetric_t5_null", "asymmetric_mean_zero_null"
        )
    }
    simulations["selected_finite_bank_alternative"] = simulate("finite_alternative", pair_count, banks, rng)
    simulations["unequal_finite_null"] = simulate(
        "unequal_finite_null", 8, 10, np.random.default_rng(SEED + 1)
    )
    print(json.dumps({"seed": SEED, "tau": TAU, "cases": cases, "synthetic_checks": simulations}, indent=2))


if __name__ == "__main__":
    main()
