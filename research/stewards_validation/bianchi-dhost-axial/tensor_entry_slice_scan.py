"""Move the higher-order reset while matching the linear reference wave."""

import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from axial_cubic import local_terms
from axial_dhost import COEFFICIENTS, PHI_RANGE, density, integrate, matter
from regular_axial import background, check_background_constraints
from tensor_feedback import integrate_feedback
from tensor_intrinsic_ricci import curvature_amplitudes
from tensor_phase_scan import quadratures
from tensor_spatial_envelope import spatial_peak


def scan():
    source = Path("tensor-retarded-budget.json").read_bytes()
    receipt = json.loads(source)
    reference, exit_clock = receipt["incoming_clock"], receipt["outgoing_clock"]
    reference_ratio = receipt["entry_ratio"]
    cuts = (reference, -.04, -.08, -.12, -.16)
    assert min(cuts) >= PHI_RANGE[0] and exit_clock <= PHI_RANGE[1]

    def shear_fraction(seed):
        h, y, s, _, _ = integrate(seed)(reference)
        return 3 * s*s / density(reference, h, y)

    seed = brentq(lambda s: shear_fraction(s) - 0.01, 0, 1e-5, xtol=5e-17)
    solution, axis = background(seed, 5e-13)
    reference_hubble = abs(solution(reference)[0])
    momentum_unit = math.exp(3 * solution(reference)[4]) * reference_hubble
    k = reference_ratio * reference_hubble * math.exp(axis(reference))
    reference_f = local_terms(solution, axis, reference, COEFFICIENTS["x3"])[4]
    proof = check_background_constraints(solution, min(cuts), exit_clock)
    state_check = np.array([solution(phi) for phi in np.linspace(min(cuts), reference, 2501)])
    constraint_minimum = min(local_terms(solution, axis, phi, COEFFICIENTS["x3"])[1]
                             for phi in np.linspace(min(cuts), exit_clock, 2501))
    assert np.max(state_check[:, 0]) < 0 and np.min(state_check[:, 1]) > 0 and constraint_minimum > 0

    def linear_operator(phi):
        _, clock_rate, _, _, mean = solution(phi)
        scale = momentum_unit / math.exp(3 * mean)
        _, _, _, _, f, _, inverse_axis_sq, _ = local_terms(solution, axis, phi, COEFFICIENTS["x3"])
        return np.array(((0., scale), (-f*k*k*inverse_axis_sq/scale, 0.))) / clock_rate

    def matrix_rhs(phi, flat):
        return (linear_operator(phi) @ flat.reshape(2, 2)).ravel()

    backward = solve_ivp(matrix_rhs, (reference, min(cuts)), np.eye(2).ravel(),
                         method="DOP853", rtol=7e-13, atol=1e-15, dense_output=True)
    assert backward.success
    phases = [row for row in receipt["cases"] if row["incoming_cubic_boundary"] == "zero_canonical_momentum"]
    results = []
    for cut in cuts:
        if cut == reference:
            matrix = np.eye(2)
            round_trip = determinant_error = 0.
        else:
            matrix = backward.sol(cut).reshape(2, 2)
            forward = solve_ivp(matrix_rhs, (cut, reference), matrix.ravel(),
                                method="Radau", rtol=7e-13, atol=1e-15)
            assert forward.success
            round_trip = float(np.max(abs(forward.y[:, -1].reshape(2, 2) - np.eye(2))))
            determinant_error = float(abs(np.linalg.det(matrix) - 1))
            assert max(round_trip, determinant_error) < 1e-10
        local_hubble = abs(solution(cut)[0])
        local_unit = math.exp(3 * solution(cut)[4]) * local_hubble
        ratio = k * math.exp(-axis(cut)) / local_hubble
        for phase_case in phases:
            phase = phase_case["incoming_phase_over_pi"]
            x, y = quadratures(math.pi * phase)
            input_vector = matrix @ np.array((x, reference_ratio * math.sqrt(reference_f) * y))
            initial_pair = (input_vector[0], input_vector[1] * momentum_unit / local_unit)
            outcomes = {}
            for method in ("DOP853", "Radau"):
                result = integrate_feedback(solution, axis, cut, exit_clock, ratio, method, 7e-13,
                                            initial_pair, include_metric_exit=True)
                linear, a1, a3 = (result["exit"][index] for index in (1, 8, 6))
                geometric = result["metric_exit"]
                ricci, _ = curvature_amplitudes(
                    linear, a1, a3, geometric["axial_log_scale"], geometric["scalar_second_harmonic"],
                )
                outcomes[method] = (linear, ricci)
            linear, ricci = outcomes["DOP853"]
            other_linear, other_ricci = outcomes["Radau"]
            solver_error = max(abs(a - b) for a, b in zip(ricci, other_ricci, strict=True))
            assert solver_error < 1e-8 * max(map(abs, ricci))
            assert abs(linear - other_linear) < 1e-10
            if cut == reference:
                assert abs(ricci[1] - phase_case["direct_curvature"]) < 1e-8 * abs(ricci[1])
                reference_linear = linear
            else:
                reference_linear = next(row["exit_linear_tensor"] for row in results
                                        if row["cut_phi"] == reference and row["reference_phase_over_pi"] == phase)
            assert abs(linear - reference_linear) < 1e-10
            results.append({
                "cut_phi": cut,
                "contraction_efolds_until_bounce": solution(cut)[4] - solution(0)[4],
                "local_wavenumber_over_hubble": ratio,
                "reference_phase_over_pi": phase,
                "initial_linear_pair": list(initial_pair),
                "reference_transfer_determinant_error": determinant_error,
                "reference_transfer_round_trip_error": round_trip,
                "exit_linear_tensor": linear,
                "exit_linear_difference_to_reference": abs(linear - reference_linear),
                "outgoing_ricci_cubic_coefficients": ricci,
                "outgoing_spatial_peak": spatial_peak(*ricci)[0],
                "cubic_two_solver_absolute_error": solver_error,
            })
    return {
        "retarded_record_sha256": hashlib.sha256(source).hexdigest(),
        "reference_clock": reference, "exit_clock": exit_clock, "fixed_comoving_k": k,
        "minimum_scalar_constraint_coefficient_on_grid": constraint_minimum,
        "background_checks": proof, "cases": results,
    }


if __name__ == "__main__":
    print(json.dumps(scan(), indent=2, allow_nan=False))
