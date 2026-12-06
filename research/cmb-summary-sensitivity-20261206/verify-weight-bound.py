"""Independently check the reported Cauchy–Schwarz bound and witness."""
import json
import math
from itertools import product
from pathlib import Path

data = json.loads(Path("inputs.json").read_text())
report = json.loads(Path("weight-bound.json").read_text())
planck, act = data["planck"], data["act"]
limiting = next(row for row in planck if row["id"] == report["limiting_alternative"])
rows = report["cases"]
expected = {(r / 100, b) for r, b in product(range(51), (0., .05))}
assert len(rows) == len(expected) and {(r["rho_ceiling"], r["offset_bound_deg"]) for r in rows} == expected
# Positive witness weights and nonnegative correlation make the variance
# monotone in each SD. The Euclidean norm bound handles larger Planck SDs.
for offset in (0., .05):
    independent = math.hypot((limiting["mean"]-offset)/limiting["sd"],
                            (act["mean"]-offset)/act["sd"])
    for case in planck:
        gain = case["mean"] - limiting["mean"]
        extra_sd = max(0, case["sd"] - limiting["sd"])
        assert gain >= independent * extra_sd

for row in rows:
    upper, rho, bound = row["upper_margin"], row["certificate_rho"], row["offset_bound_deg"]
    assert 0 <= rho <= row["rho_ceiling"]
    p_sd, a_sd = limiting["sd"], act["sd"]
    p_mean, a_mean = limiting["mean"] - bound, act["mean"] - bound
    cov = rho * p_sd * a_sd
    determinant = p_sd**2 * a_sd**2 - cov**2
    quadratic = (p_mean**2*a_sd**2 - 2*p_mean*a_mean*cov + a_mean**2*p_sd**2) / determinant
    assert abs(upper**2 - quadratic) < 1e-12
    weight = row["planck_weight"]
    assert 0 <= weight <= 1
    witness = {}
    for case in planck:
        mean = weight * case["mean"] + (1-weight) * act["mean"] - bound
        moment = (weight * case["sd"])**2 + ((1-weight)*a_sd)**2
        moment += 2 * row["rho_ceiling"] * weight * (1-weight) * case["sd"] * a_sd
        witness[case["id"]] = max(0, mean) / math.sqrt(moment)
    assert all(abs(value - row["alternative_margins"][key]) < 1e-12 for key, value in witness.items())
    assert abs(min(witness.values()) - upper) < 1e-12 and row["attained"] and upper < 3
print(json.dumps({"certificates_verified": len(rows), "affine_bound_below_three": True,
                  "common_weight_witnesses_verified": len(rows), "continuous_foreground_dominance": True}))
