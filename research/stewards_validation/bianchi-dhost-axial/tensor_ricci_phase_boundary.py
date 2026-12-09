"""Scan the outgoing intrinsic curvature across phase and cubic preparation."""
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from numpy.polynomial import Polynomial
from scipy.optimize import brentq

from axial_cubic import local_terms
from axial_dhost import COEFFICIENTS, density, integrate, matter
from regular_axial import background
from tensor_feedback import integrate_feedback
from tensor_intrinsic_ricci import curvature_amplitudes
from tensor_phase_scan import BASIS_PHASES, CHECK_PHASES, cubic_row, maximum_phase, quadratures
from tensor_spatial_envelope import analyse, real_angles


def scan():
    left = brentq(lambda phi: matter(phi)[0] - 1, -0.12, 0)
    right = brentq(lambda phi: matter(phi)[0] - 1, 0, 0.16)

    def shear_fraction(seed):
        h, y, s, _, _ = integrate(seed)(left)
        return 3 * s*s / density(left, h, y)

    seed = brentq(lambda s: shear_fraction(s) - 0.01, 0, 1e-5, xtol=5e-17)
    solution, axis = background(seed, 5e-13)
    f_entry = local_terms(solution, axis, left, COEFFICIENTS["x3"])[4]
    design = np.stack([cubic_row(theta) for theta in BASIS_PHASES])
    phase_source = Path("tensor-intrinsic-ricci.json").read_bytes()
    parent_cases = json.loads(phase_source)["cases"]
    records = []
    for ratio in sorted({case["entry_ratio"] for case in parent_cases}):
        pivot = math.sqrt(f_entry) * ratio
        for boundary in ("zero_canonical_momentum", "zero_coordinate_velocity"):
            def evaluate(theta, method="DOP853"):
                x, y = quadratures(theta)
                result = integrate_feedback(
                    solution, axis, left, right, ratio, method, 7e-13, (x, pivot*y),
                    zero_initial_cubic_velocity=boundary == "zero_coordinate_velocity",
                    include_metric_exit=True,
                )
                metric = result["metric_exit"]
                linear, fundamental, third = (result["exit"][index] for index in (1, 8, 6))
                amplitudes, _ = curvature_amplitudes(
                    linear, fundamental, third, metric["axial_log_scale"], metric["scalar_second_harmonic"],
                )
                return np.asarray(amplitudes)

            basis = np.stack([evaluate(theta) for theta in BASIS_PHASES])
            coefficients = np.linalg.solve(design, basis)
            scale = float(np.max(abs(coefficients)))
            held_out = []
            for theta in CHECK_PHASES:
                expected = cubic_row(theta) @ coefficients
                direct = evaluate(theta)
                error = float(np.max(abs(direct - expected)))
                assert error < 1e-8 * scale
                held_out.append({"phase_over_pi": theta / math.pi, "expected": expected.tolist(),
                                 "direct": direct.tolist(), "absolute_error": error})

            third = maximum_phase(coefficients[:, 1])
            antinode = maximum_phase(coefficients.sum(axis=1))
            envelope = analyse({"entry_ratio": ratio, "coefficients": coefficients,
                                "outgoing_antinode_maximum": antinode})
            theta = math.pi * third["theta_over_pi"]
            direct = evaluate(theta, "Radau")
            expected = cubic_row(theta) @ coefficients
            error = float(np.max(abs(direct - expected)))
            assert error < 1e-8 * scale
            nodal_angles = real_angles(Polynomial(coefficients[:, 1] / scale))
            if abs(coefficients[-1, 1]) < 1e-12 * scale:
                nodal_angles.append(math.pi / 2)
            assert nodal_angles
            nodal_checks = []
            for phase in sorted(nodal_angles):
                predicted = cubic_row(phase) @ coefficients
                direct_node = evaluate(phase)
                assert abs(predicted[1]) < 1e-10 * scale
                assert np.max(abs(direct_node - predicted)) < 1e-8 * scale
                nodal_checks.append({"phase_over_pi": phase / math.pi, "fitted": predicted.tolist(),
                                     "direct": direct_node.tolist()})

            if boundary == "zero_canonical_momentum":
                for parent in (row for row in parent_cases if row["entry_ratio"] == ratio):
                    prior = np.array(parent["ricci_cubic_coefficients_actual_length"])
                    predicted = cubic_row(math.pi * parent["phase_over_pi"]) @ coefficients
                    assert np.max(abs(prior - predicted)) < 1e-8 * scale

            records.append({
                "entry_ratio": ratio, "incoming_cubic_boundary": boundary,
                "coefficients": coefficients.tolist(), "third_harmonic_maximum": third,
                "third_harmonic_zero_phases_over_pi": [node["phase_over_pi"] for node in nodal_checks],
                "third_harmonic_zero_checks": nodal_checks,
                "antinode_maximum": antinode, "spatial_envelope": envelope,
                "held_out_phases": held_out, "radau_at_third_harmonic_peak": direct.tolist(),
                "radau_absolute_error": error,
            })
    return {"curvature_input_sha256": hashlib.sha256(phase_source).hexdigest(),
            "incoming_shear_fraction": shear_fraction(seed), "cases": records}


if __name__ == "__main__":
    print(json.dumps(scan(), indent=2, allow_nan=False))
