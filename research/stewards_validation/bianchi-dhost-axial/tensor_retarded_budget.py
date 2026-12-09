"""Resolve where the outgoing curvature response is sourced in scalar time."""
import hashlib
import json
import math
from pathlib import Path

from scipy.optimize import brentq

from axial_cubic import local_terms
from axial_dhost import COEFFICIENTS, density, integrate, matter
from regular_axial import background
from tensor_feedback import integrate_feedback
from tensor_phase_scan import quadratures


def run():
    source = Path("tensor-ricci-phase-boundary.json").read_bytes()
    scan = json.loads(source)["cases"]
    ratio = max(row["entry_ratio"] for row in scan)
    reference = next(row for row in scan if row["entry_ratio"] == ratio
                     and row["incoming_cubic_boundary"] == "zero_canonical_momentum")
    phase = reference["third_harmonic_maximum"]["theta_over_pi"]
    left = brentq(lambda phi: matter(phi)[0] - 1, -0.12, 0)
    right = brentq(lambda phi: matter(phi)[0] - 1, 0, 0.16)

    def shear_fraction(seed):
        h, y, s, _, _ = integrate(seed)(left)
        return 3 * s*s / density(left, h, y)

    seed = brentq(lambda s: shear_fraction(s) - 0.01, 0, 1e-5, xtol=5e-17)
    solution, axis = background(seed, 5e-13)
    f_entry = local_terms(solution, axis, left, COEFFICIENTS["x3"])[4]
    records = []
    for incoming_phase in (0, phase):
        x, y = quadratures(math.pi * incoming_phase)
        pair = (x, math.sqrt(f_entry) * ratio * y)
        for boundary in (False, True):
            outcomes = {}
            for method in ("DOP853", "Radau"):
                result = integrate_feedback(solution, axis, left, right, ratio, method, 7e-13, pair,
                                            zero_initial_cubic_velocity=boundary, include_retarded_budget=True)
                outcomes[method] = result["retarded_budget"]
            first, second = (outcomes[key] for key in ("DOP853", "Radau"))
            errors = []
            for key in ("incoming_propagated", "outgoing_geometry", "direct_curvature"):
                errors.append(abs(first[key] - second[key]))
            for a, b in zip(first["windows"], second["windows"], strict=True):
                errors.extend(abs(u["weighted_source"] - v["weighted_source"])
                              for u, v in zip(a["intervals"], b["intervals"], strict=True))
            max_error = max(errors)
            assert max_error < 1e-8 * abs(first["direct_curvature"])
            records.append({"incoming_phase_over_pi": incoming_phase,
                            "incoming_cubic_boundary": "zero_coordinate_velocity" if boundary else "zero_canonical_momentum",
                            "maximum_two_solver_difference": max_error, **first})
        first, second = records[-2:]
        for a, b in zip(first["windows"], second["windows"], strict=True):
            for u, v in zip(a["intervals"], b["intervals"], strict=True):
                assert abs(u["weighted_source"] - v["weighted_source"]) < 1e-8 * abs(first["direct_curvature"])
        assert abs(first["outgoing_geometry"] - second["outgoing_geometry"]) < 1e-8 * abs(first["direct_curvature"])
    return {"phase_scan_sha256": hashlib.sha256(source).hexdigest(), "entry_ratio": ratio,
            "incoming_clock": left, "outgoing_clock": right, "cases": records}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
