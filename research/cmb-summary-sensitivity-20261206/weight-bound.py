"""Certify the best worst-case affine Gaussian summary margin."""
import argparse
import json
import math
from pathlib import Path


def margin(planck, act, weight, rho_ceiling, offset):
    act_weight = 1 - weight
    rho = rho_ceiling if weight * act_weight >= 0 else 0
    a, p = act_weight * act["sd"], weight * planck["sd"]
    variance = a*a + p*p + 2*rho*a*p
    mean = weight * planck["mean"] + act_weight * act["mean"] - offset
    return max(0, mean) / math.sqrt(variance)


def certificate(planck, act, limiting, rho_ceiling, offset):
    a = (act["mean"] - offset) / act["sd"]
    p = (limiting["mean"] - offset) / limiting["sd"]
    if not 0 < p < a or not 0 <= rho_ceiling < 1:
        raise ValueError("The certificate requires 0 < p < a and 0 <= rho < 1")
    critical_rho = p / a
    rho = min(rho_ceiling, critical_rho)
    # The no-353 mean gives a Cauchy–Schwarz upper bound at this admissible rho.
    if rho == critical_rho:
        upper, weight = a, 0.
    else:
        upper = math.hypot(a, (p - rho*a) / math.sqrt(1 - rho*rho))
        planck_factor = (p - rho*a) / limiting["sd"]
        act_factor = (a - rho*p) / act["sd"]
        weight = planck_factor / (planck_factor + act_factor)
    # A common signed affine weight is feasible across every alternative.
    margins = {case["id"]: margin(case, act, weight, rho_ceiling, offset) for case in planck}
    lower = min(margins.values())
    if lower > upper + 1e-12:
        raise ArithmeticError("The witness exceeded the upper bound")
    return {"rho_ceiling": rho_ceiling, "offset_bound_deg": offset,
            "certificate_rho": rho, "sharp_threshold_rho": critical_rho,
            "planck_weight": weight, "upper_margin": upper, "witness_margin": lower,
            "attained": math.isclose(upper, lower, rel_tol=0, abs_tol=1e-12),
            "alternative_margins": margins}


def audit(data):
    planck, act = data["planck"], data["act"]
    limiting = next(case for case in planck if case["id"] == "no-353")
    return {"limiting_alternative": limiting["id"], "act_summary": act["id"], "cases": [
        certificate(planck, act, limiting, step / 100, offset)
        for offset in (0., .05) for step in range(51)
    ]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    results = audit(json.loads(args.inputs.read_text()))
    args.output.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
