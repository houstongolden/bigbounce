"""Compare transverse induced Ricci eigenvalues on the outgoing scalar slice."""

import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

from axial_cubic import local_terms
from axial_dhost import COEFFICIENTS, density, integrate, matter
from regular_axial import background
from tensor_feedback import integrate_feedback
from tensor_spatial_envelope import spatial_peak


def curvature_amplitudes(linear, fundamental, third, axial, scalar):
    actual = (fundamental - 2 * linear * scalar, 9 * third + 2 * linear * scalar)
    return actual, (actual[0] - 2 * axial * linear, actual[1])


def evaluate_exact(q, amplitude, axial, scalar, distort):
    """Compute R_x-R_y from the two log warp factors along a chart xi."""
    linear, fundamental, third = np.asarray(amplitude, dtype=np.longdouble)
    eps = np.longdouble("0.25")
    q = np.asarray(q, dtype=np.longdouble)
    if distort:
        shift = np.longdouble("0.13")
        jacobian = 1 + 2 * shift * np.cos(2 * q)
        jacobian_derivative = -4 * shift * np.sin(2 * q)
        phase = q + shift * np.sin(2 * q)
    else:
        jacobian, jacobian_derivative, phase = 1, 0, q

    zeta_prime = -2 * eps**2 * scalar * np.sin(2 * phase)
    zeta_second = -4 * eps**2 * scalar * np.cos(2 * phase)
    tensor_prime = -(eps * linear + eps**3 * fundamental) * np.sin(phase) - 3 * eps**3 * third * np.sin(3 * phase)
    tensor_second = -(eps * linear + eps**3 * fundamental) * np.cos(phase) - 9 * eps**3 * third * np.cos(3 * phase)
    axial_scale = np.exp(eps**2 * axial)
    metric_factor = axial_scale * jacobian
    metric_log_derivative = jacobian_derivative / jacobian

    def derivative(prime, second):
        chart_prime = prime * jacobian
        chart_second = second * jacobian**2 + prime * jacobian_derivative
        return chart_prime / metric_factor, (chart_second - metric_log_derivative * chart_prime) / metric_factor**2

    px, pxx = derivative(zeta_prime + tensor_prime, zeta_second + tensor_second)
    py, pyy = derivative(zeta_prime - tensor_prime, zeta_second - tensor_second)
    ricci_x = -pxx - px * (px + py)
    ricci_y = -pyy - py * (px + py)
    return phase, (ricci_x - ricci_y) * axial_scale**2 / 2


def checks(amplitude, axial, scalar, coefficients):
    grid = np.linspace(0, np.pi, 513)
    phase, warped = evaluate_exact(grid, amplitude, axial, scalar, True)
    _, straight = evaluate_exact(phase, amplitude, axial, scalar, False)
    reparam_error = float(np.max(abs(warped - straight)))
    eps = np.longdouble("0.25")
    predicted = eps * amplitude[0] * np.cos(phase) + eps**3 * (
        coefficients[0] * np.cos(phase) + coefficients[1] * np.cos(3 * phase)
    )
    residual_per_eps3 = float(np.max(abs(straight - predicted)) / eps**3)
    assert reparam_error < 5e-16, reparam_error
    assert residual_per_eps3 < 1e-5 * max(map(abs, coefficients)) + 5e-14, residual_per_eps3
    return {"fixed_proper_phase_reparameterization_absolute_error": reparam_error,
            "exact_metric_error_per_epsilon_cubed_at_epsilon_0_25": residual_per_eps3}


def run(source):
    left = brentq(lambda phi: matter(phi)[0] - 1, -0.12, 0)
    right = brentq(lambda phi: matter(phi)[0] - 1, 0, 0.16)

    def shear_fraction(seed):
        h, y, s, _, _ = integrate(seed)(left)
        return 3 * s*s / density(left, h, y)

    seed = brentq(lambda s: shear_fraction(s) - 0.01, 0, 1e-5, xtol=5e-17)
    solution, axis = background(seed, 5e-13)
    f_entry = local_terms(solution, axis, left, COEFFICIENTS["x3"])[4]
    rows = []
    for case in source["cases"]:
        ratio = case["entry_ratio"]
        phases = (("zero_incoming_velocity", 0), ("metric_peak_phase", case["spatial_maximum"]["incoming_phase_over_pi"]))
        for label, phase in phases:
            theta = phase * math.pi
            initial = (math.cos(theta), math.sqrt(f_entry) * ratio * math.sin(theta))
            outputs = {}
            for method in ("DOP853", "Radau"):
                result = integrate_feedback(solution, axis, left, right, ratio, method, 7e-13, initial,
                                            include_metric_exit=True)
                amplitude = [result["exit"][index] for index in (1, 8, 6)]
                metric = result["metric_exit"]
                axial, scalar = metric["axial_log_scale"], metric["scalar_second_harmonic"]
                actual, unperturbed = curvature_amplitudes(*amplitude, axial, scalar)
                outputs[method] = (amplitude, axial, scalar, actual, unperturbed)
            amplitude, axial, scalar, actual, unperturbed = outputs["DOP853"]
            solver_difference = max(abs(a - b) for a, b in zip(actual, outputs["Radau"][3]))
            assert solver_difference < 1e-8 * max(map(abs, actual))
            peak, position = spatial_peak(*actual)
            rows.append({"entry_ratio": ratio, "phase": label, "phase_over_pi": phase,
                         "outgoing_linear_tensor": amplitude[0], "outgoing_axial_log_scale": axial,
                         "outgoing_scalar_second_harmonic": scalar,
                         "ricci_cubic_coefficients_actual_length": actual,
                         "ricci_cubic_coefficients_background_length": unperturbed,
                         "ricci_cubic_antinode_actual_length": sum(actual),
                         "ricci_cubic_peak_actual_length": peak, "ricci_peak_position_over_pi": position / math.pi,
                         "ricci_cubic_rms_actual_length": math.hypot(*actual) / math.sqrt(2),
                         "maximum_solver_coefficient_difference": solver_difference,
                         **checks(amplitude, axial, scalar, actual)})
    return rows


if __name__ == "__main__":
    raw = Path("tensor-spatial-envelope.json").read_bytes()
    result = {"input_sha256": hashlib.sha256(raw).hexdigest(), "cases": run(json.loads(raw))}
    print(json.dumps(result, indent=2, allow_nan=False))
