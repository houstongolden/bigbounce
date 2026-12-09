"""Independent integration at the maximum phase from the spatial envelope."""
import json
import math
from pathlib import Path

from scipy.optimize import brentq

from axial_cubic import local_terms
from axial_dhost import COEFFICIENTS, density, integrate, matter
from regular_axial import background
from tensor_feedback import integrate_feedback

envelope = json.loads(Path("tensor-spatial-envelope.json").read_text())["cases"][-1]
prediction = envelope["spatial_maximum"]
ratio = envelope["entry_ratio"]
theta = prediction["incoming_phase_over_pi"] * math.pi
u = prediction["outgoing_position_over_pi"] * math.pi
left = brentq(lambda p: matter(p)[0] - 1, -0.12, 0)
right = brentq(lambda p: matter(p)[0] - 1, 0, 0.16)


def shear_fraction(seed):
    h, y, s, _, _ = integrate(seed)(left)
    return 3 * s*s / density(left, h, y)


seed = brentq(lambda s: shear_fraction(s) - 0.01, 0, 1e-5, xtol=5e-17)
solution, axis = background(seed, 5e-13)
f_entry = local_terms(solution, axis, left, COEFFICIENTS["x3"])[4]
initial = (math.cos(theta), math.sqrt(f_entry) * ratio * math.sin(theta))
checks = []
for method in ("DOP853", "Radau"):
    trajectory = integrate_feedback(solution, axis, left, right, ratio, method, 7e-13, initial)
    a1, a3 = trajectory["exit"][8], trajectory["exit"][6]
    projected = abs(a1 * math.cos(u) + a3 * math.cos(3 * u))
    residual = abs(projected - prediction["peak"])
    assert residual < 1e-8 * prediction["peak"]
    checks.append({"method": method, "predicted_peak": prediction["peak"], "direct_projection": projected,
                   "absolute_delta": residual})
print(json.dumps(checks, indent=2))
