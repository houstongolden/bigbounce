"""Refine the angular quadrupole integral at each tested physical wavelength."""
import json
from pathlib import Path

import numpy as np
from scipy.special import eval_legendre, roots_legendre

from coupled_modes import solve

here = Path(__file__).parent
checked = []
for row in json.loads((here / "result.json").read_text())["rows"]:
    k = row["K_f_over_isotropic_h_f"]
    reported = row["result"]["scalar_quadrupole_over_monopole"]
    estimates = {}
    for count in (48, 96):
        x, weight = roots_legendre(count)
        angles = (x+1)/2
        _, covariance, _, _ = solve(k, angles)
        power = covariance[:, 0, 0].real
        estimates[str(count)] = float(5*(weight@(power*eval_legendre(2, angles)))/(weight@power))
    assert abs(estimates["96"]-estimates["48"]) < 1e-6
    assert abs(estimates["96"]-reported) < 1e-5
    checked.append({"K_f_over_isotropic_h_f": k, "quadrupole": {"12":reported, **estimates}})
print(json.dumps(checked, indent=2, allow_nan=False))
