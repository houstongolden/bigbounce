"""Audit Gaussian Planck–ACT summary sensitivity without fitting sky spectra."""
import argparse
import json
import math
from pathlib import Path
from statistics import NormalDist

Z95 = NormalDist().inv_cdf(.975)
NORMAL = NormalDist()


def combined(planck, act, rho, gls=False):
    a, b = planck["sd"], act["sd"]
    covariance = rho * a * b
    assert -1 < rho < 1 and a > 0 and b > 0
    w = (b*b - covariance if gls else b*b) / (a*a + b*b - (2*covariance if gls else 0))
    other = 1 - w
    mean = math.fsum((w*planck["mean"], other*act["mean"]))
    variance = math.fsum((w*w*a*a, other*other*b*b, 2*w*other*covariance))
    return mean, math.sqrt(variance), w


def exact_symmetric_radius(sd, bound):
    """Invert the worst-case Gaussian coverage for a symmetric interval."""
    lower = bound
    upper = bound + Z95 * sd
    for _ in range(55):
        midpoint = (lower + upper) / 2
        coverage = NORMAL.cdf((midpoint - bound) / sd) - NORMAL.cdf((-midpoint - bound) / sd)
        if coverage >= .95:
            upper = midpoint
        else:
            lower = midpoint
    return upper


def sensitivity(mean, sd, bound, fixed):
    def q(beta):
        return (max(0., abs(mean - beta) - bound) / sd)**2
    exact = exact_symmetric_radius(sd, bound)
    return {
        "worst_positive_null_margin": max(0., mean - bound) / sd,
        "log_profile_lr_fixed_vs_zero": (q(0.) - q(fixed)) / 2,
        "bias_allowance_at_margin_3": mean - 3*sd if mean >= 3*sd else None,
        "conservative_95_interval": [mean - bound - Z95*sd, mean + bound + Z95*sd],
        "exact_symmetric_95_interval": [mean - exact, mean + exact],
    }


def evaluate(data):
    cases = []
    for planck in data["planck"]:
        # Positive fixed weights imply the worst variance is at the upper rho endpoint.
        points = []
        for rho in data["rho_grid"]:
            mean, sd, weight = combined(planck, data["act"], rho)
            points.append({"rho": rho, "beta": mean, "sd": sd, "planck_weight": weight,
                           "bias": [{"bound": bound, **sensitivity(mean, sd, bound, data["fixed_angle"])}
                                    for bound in data["common_bias_grid"]]})
        cases.append({"id": planck["id"], "label": planck["label"], "points": points})

    legacy, act = data["planck"][0], data["act"]
    rho = data["gls_counterexample_rho"]
    mean, sd, weight = combined(legacy, act, rho, gls=True)
    return {
        "cases": cases,
        "gls": {
            "planck_weight_zero_at_rho": act["sd"]/legacy["sd"],
            "counterexample": {"rho": rho, "beta": mean, "sd": sd, "planck_weight": weight,
                               "standardized_null_margin": mean/sd},
        },
        "model": "Gaussian summary sensitivity only",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = evaluate(json.loads(args.input.read_text()))
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
