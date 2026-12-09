"""Check the geometric content of the two incoming DHOST tensor preparations."""
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from axial_cubic import local_terms
from axial_dhost import COEFFICIENTS, density, integrate, matter
from homogeneous_metric_response import force
from homogeneous_tensor_contact import coefficients
from regular_axial import background
from second_harmonic_response import auxiliary_sources, regular_scalar
from tensor_feedback import tensor_sources
from tensor_phase_scan import quadratures


def initial_shear(amplitude, velocity, hubble, lapse0, lapse2, shift2, coordinate_rates):
    """Project the cubic coefficient of (Kx-Ky)/(2 |H_in|) directly from ADM data."""
    phase = np.arange(64) * (2 * np.pi / 64)
    cos1, cos2, cos3 = (np.cos(harmonic * phase) for harmonic in (1, 2, 3))
    # Differentiate the exact truncated expression after dividing out epsilon.
    squared_amplitude = 1e-24j
    lapse = 1 + squared_amplitude * (lapse0 + lapse2 * cos2)
    derivative = velocity * cos1 + squared_amplitude * (coordinate_rates[0] * cos1 + coordinate_rates[1] * cos3)
    advection = -squared_amplitude * shift2 * amplitude * np.sin(2 * phase) * np.sin(phase) / 2
    curvature = ((derivative - advection) / lapse / hubble).imag / squared_amplitude.imag
    return np.array([2 * np.mean(curvature * cos1), 2 * np.mean(curvature * cos3)])


def run():
    source = Path("tensor-retarded-budget.json").read_bytes()
    retarded = json.loads(source)
    left, right = retarded["incoming_clock"], retarded["outgoing_clock"]

    def shear_fraction(seed):
        h, y, s, _, _ = integrate(seed)(left)
        return 3 * s*s / density(left, h, y)

    seed = brentq(lambda s: shear_fraction(s) - 0.01, 0, 1e-5, xtol=5e-17)
    solution, axis = background(seed, 5e-13)
    h = solution(left)[0]
    hubble = abs(h)
    unit = math.exp(3 * solution(left)[4]) * hubble
    D, C, B, delta, f_entry, g_entry, _, _ = local_terms(solution, axis, left, COEFFICIENTS["x3"])
    rows = []
    for ratio in (.05, .10, .25, .50):
        entry_k = ratio * hubble
        k = entry_k * math.exp(axis(left))

        def homogeneous_third(phi, state):
            _, clock_rate, _, _, mean = solution(phi)
            scale = unit / math.exp(3 * mean)
            local = local_terms(solution, axis, phi, COEFFICIENTS["x3"])
            f, inverse_axial_squared = local[4], local[6]
            a, momentum = state
            return np.array((scale * momentum, -9 * f * k*k * inverse_axial_squared * a / scale)) / clock_rate

        transfer = {}
        for method in ("DOP853", "Radau"):
            result = solve_ivp(homogeneous_third, (left, right), (0., 1.),
                               method=method, rtol=7e-13, atol=1e-15)
            assert result.success
            transfer[method] = float(9 * result.y[0, -1])
        assert abs(transfer["DOP853"] - transfer["Radau"]) < 1e-9 * abs(transfer["DOP853"])
        for prior in retarded["cases"]:
            phase = prior["incoming_phase_over_pi"]
            boundary = prior["incoming_cubic_boundary"]
            a, y = quadratures(math.pi * phase)
            v = math.sqrt(f_entry) * entry_k * y
            _, lapse0 = force(coefficients(solution, left), h, (0.,)*4, v*v/2, (entry_k*a)**2/2)
            _, _, lapse2, shift2, _ = regular_scalar(
                0., 0., (D, C, B, delta, f_entry, g_entry, 4*entry_k*entry_k),
                auxiliary_sources(a, v, entry_k, f_entry, g_entry),
            )
            parts = tensor_sources(a, v, entry_k, f_entry, g_entry, (0., 0., lapse0), (0., lapse2, shift2))
            known_rates = np.array((parts[0][0] + parts[1][0], parts[2][0]))
            coordinate_velocity_zero = boundary == "zero_coordinate_velocity"
            momentum = -known_rates / hubble if coordinate_velocity_zero else np.zeros(2)
            rates = known_rates + momentum * hubble
            measured = initial_shear(a, v, hubble, lapse0, lapse2, shift2, rates)
            residual = float(np.max(abs(momentum - measured)))
            assert residual < 1e-12 * max(float(np.max(abs(known_rates / hubble))), 1e-20)
            propagated = float(transfer["DOP853"] * momentum[1])
            existing_check = None
            if ratio == retarded["entry_ratio"]:
                existing_check = abs(propagated - prior["incoming_propagated"])
                assert existing_check < 1e-9 * max(abs(propagated), 1e-20)
            rows.append({
                "entry_ratio": ratio, "incoming_phase_over_pi": phase, "incoming_cubic_boundary": boundary,
                "initial_intrinsic_cubic_harmonics": [0, 0],
                "initial_extrinsic_cubic_harmonics": measured.tolist(),
                "initial_extrinsic_projection_error": residual,
                "propagated_outgoing_curvature_third": propagated,
                "homogeneous_solver_transfer": transfer,
                "prior_adjoint_propagation_error": existing_check,
            })
    return {"retarded_source_sha256": hashlib.sha256(source).hexdigest(), "cases": rows}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
