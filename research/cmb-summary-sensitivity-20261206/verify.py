"""Cross-check analytic estimates, Gaussian coverage, and the archived limit."""
import argparse
import json
import math
from pathlib import Path
from statistics import NormalDist

parser = argparse.ArgumentParser(description=__doc__)
for name in ("input", "output", "legacy", "receipt"):
    parser.add_argument(name, type=Path)
args = parser.parse_args()
data, result, legacy = [json.loads(path.read_text()) for path in (args.input, args.output, args.legacy)]
legacy = legacy["primary_combination"]
act = data["act"]
normal = NormalDist()
comparison_count = 0
minimum_coverage = 1.
minimum_exact_coverage = 1.
coverage_cases = 0

for source, case in zip(data["planck"], result["cases"], strict=True):
    assert source["id"] == case["id"]
    variance_p = source["sd"]**2
    variance_a = act["sd"]**2
    ratio = variance_a / variance_p
    expected_mean = (act["mean"] + ratio*source["mean"]) / (1 + ratio)
    for point, rho in zip(case["points"], data["rho_grid"], strict=True):
        expected_v = variance_a * (1 + ratio + 2*rho*math.sqrt(ratio)) / (1 + ratio)**2
        assert math.isclose(point["beta"], expected_mean, abs_tol=1e-14)
        assert math.isclose(point["sd"]**2, expected_v, abs_tol=1e-14)
        for bias, bound in zip(point["bias"], data["common_bias_grid"], strict=True):
            assert bias["bound"] == bound
            z = max(0., (expected_mean - bound)/math.sqrt(expected_v))
            assert math.isclose(bias["worst_positive_null_margin"], z, abs_tol=1e-14)
            # Recover the radius from the recorded interval. Evaluate coverage
            # at the worst tested additive shift for smaller or equal correlation.
            low, high = bias["conservative_95_interval"]
            radius = (high - low) / 2
            assert math.isclose((high + low) / 2, expected_mean, abs_tol=1e-14)
            exact_low, exact_high = bias["exact_symmetric_95_interval"]
            exact = (exact_high - exact_low) / 2
            assert math.isclose((exact_high + exact_low) / 2, expected_mean, abs_tol=1e-14)
            assert bound < exact <= radius + 1e-14
            worst_law = NormalDist(bound, math.sqrt(expected_v))
            assert math.isclose(worst_law.cdf(exact) - worst_law.cdf(-exact), .95, abs_tol=1e-12)
            assert worst_law.cdf(exact - 1e-6) - worst_law.cdf(-exact + 1e-6) < .95
            for rho_fraction in (0., .25, .5, .75, 1.):
                variance = variance_a * (1 + ratio + 2*rho*rho_fraction*math.sqrt(ratio)) / (1 + ratio)**2
                for shift in (-bound, 0., bound):
                    law = NormalDist(shift, math.sqrt(variance))
                    coverage = law.cdf(radius) - law.cdf(-radius)
                    minimum_coverage = min(minimum_coverage, coverage)
                    assert coverage >= .95 - 1e-12
                    exact_coverage = law.cdf(exact) - law.cdf(-exact)
                    assert exact_coverage >= .95 - 1e-12
                    minimum_exact_coverage = min(minimum_exact_coverage, exact_coverage)
                    coverage_cases += 1
            comparison_count += 1

start = result["cases"][0]["points"][0]
assert round(start["beta"], 4) == legacy["beta"]
assert round(start["sd"], 4) == legacy["sigma"]
assert round(start["bias"][0]["worst_positive_null_margin"], 2) == legacy["significance"]
assert math.isclose(result["cases"][0]["points"][-1]["bias"][0]["bias_allowance_at_margin_3"],
                    .018676476745792037, abs_tol=1e-14)
gls = result["gls"]["counterexample"]
assert gls["planck_weight"] < 0 and gls["rho"] < 1.
assert gls["standardized_null_margin"] > start["bias"][0]["worst_positive_null_margin"]
args.receipt.write_text(json.dumps({
    "passed": True,
    "published_summary_rows": 8,
    "fixed_weight_sensitivity_comparisons": comparison_count,
    "analytic_coverage_cases": coverage_cases,
    "min_gaussian_coverage": minimum_coverage,
    "exact_interval_coverage_cases": coverage_cases,
    "min_exact_coverage": minimum_exact_coverage,
    "legacy_result_reproduced": True,
    "negative_weight_counterexample": True,
}, indent=2)+"\n")
