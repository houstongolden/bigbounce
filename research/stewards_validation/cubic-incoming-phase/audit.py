"""Measure frequency-variation scales in the frozen BigBounce axial background."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp, trapezoid
from scipy.optimize import brentq

paper = Path(__file__).resolve().parents[3] / "papers/cubic-boundary-response"
sys.path.insert(0, str(paper / "code"))
from axial_dhost import COEFFICIENTS, density, integrate, rhs
from axial_cubic import local_terms

archived = json.loads((paper / "data/transport-replay.json").read_text())
anchor = archived["reference_phi"]
entry = archived["early_phi"]
k = archived["fixed_k"]
profiles = COEFFICIENTS["x3"]
gain_receipt_path = Path(__file__).resolve().parent.parent / "cubic-boundary-gain/receipt.json"
gain_receipt = json.loads(gain_receipt_path.read_text())
gain_zero_ratio = gain_receipt["first_coordinate_zero"]["k_over_reference_k"]


def mismatch(initial_shear):
    h, velocity, shear, *_ = integrate(initial_shear)(anchor)
    return 3 * shear**2 / density(anchor, h, velocity) - 0.01


seed = brentq(mismatch, 0, 1e-5, xtol=5e-17)
bounce_velocity = float(integrate(seed)(0)[1])


def flow(field, state):
    h, velocity, shear, *_ = state
    return np.array((*rhs(field, h, velocity, shear), 1, h, h + 2 * shear)) / velocity


def solve(method, sample_count, step):
    trace = solve_ivp(
        flow, (0, -0.42), [0, bounce_velocity, seed, 0, 0, 0], method=method,
        rtol=1e-13, atol=[1e-17, 1e-17, 1e-18, 1e-13, 1e-15, 1e-15], dense_output=True,
    )
    if not trace.success:
        raise RuntimeError(trace.message)

    def state(field):
        return trace.sol(field)[:5]

    def axis(field):
        return trace.sol(field)[5]

    def frequency_parts(field):
        h, velocity, shear, *_ = state(field)
        gradient = local_terms(state, axis, field, profiles)
        f, inverse_scale_squared = gradient[4], gradient[6]
        h_dot = rhs(field, h, velocity, shear)[0]
        return np.array([f * k**2 * inverse_scale_squared, -1.5 * h_dot - 2.25 * h**2])

    turnaround = brentq(lambda field: state(field)[0], -0.42, -0.28, xtol=1e-14)
    fields = np.linspace(turnaround + 0.0001, entry, sample_count)
    velocities = trace.sol(fields)[1]
    if np.any(~np.isfinite(velocities)) or np.any(velocities <= 0):
        raise ValueError("Nonpositive or nonfinite field-clock rate in sample window")
    terms = np.array([frequency_parts(field) for field in fields])
    derivatives = np.array([
        (frequency_parts(field + step) - frequency_parts(field - step)) / (2 * step)
        for field in fields
    ]) * velocities[:, None]

    def diagnostic(factor):
        weights = [factor**2, 1]
        omega_squared = terms @ weights
        if np.any(~np.isfinite(omega_squared)) or np.any(omega_squared <= 0):
            raise ValueError("Nonpositive or nonfinite frequency in sample window")
        rate = abs(derivatives @ weights) / (2 * omega_squared**1.5)
        cycles = trapezoid(np.sqrt(omega_squared) / velocities, fields) / (2 * np.pi)
        return {"minimum": float(min(rate)), "maximum": float(max(rate)), "cycles": float(cycles)}

    def crossing(threshold):
        args = np.geomspace(1, 3000, 512)
        values = [diagnostic(factor)["maximum"] for factor in args]
        indices = [i for i, pair in enumerate(zip(values, values[1:]))
                   if pair[0] > threshold >= pair[1]]
        if not indices:
            raise ValueError(f"No sampled downward crossing of {threshold}")
        i = indices[0]
        factor = brentq(lambda factor: diagnostic(factor)["maximum"] - threshold, args[i], args[i + 1])
        return {"factor": factor, **diagnostic(factor)}

    def phase_crossing(cycles):
        factor = brentq(lambda factor: diagnostic(factor)["cycles"] - cycles, 1, 3000)
        return {"factor": factor, **diagnostic(factor)}

    return {
        "gain_zero_wavenumber_ratio": gain_zero_ratio,
        "at_gain_zero": {
            "fundamental": diagnostic(gain_zero_ratio),
            "third_harmonic": diagnostic(3 * gain_zero_ratio),
        },
        "method": method, "samples": sample_count, "field_derivative_step": step,
        "field_range": [float(fields[0]), float(fields[-1])],
        "reference": diagnostic(1),
        "representative_factors": {str(factor): diagnostic(factor) for factor in (5, 10, 30, 100, 300)},
        "crossings": {str(threshold): crossing(threshold) for threshold in (0.1, 0.01)},
        "phase_crossings": {str(cycles): phase_crossing(cycles) for cycles in (1, 3)},
        "curve": [{"factor": float(factor), **diagnostic(factor)}
                  for factor in np.geomspace(1, 1600, 225)],
    }


cases = [solve("DOP853", 401, 1e-5), solve("Radau", 801, 5e-6)]
print(json.dumps(cases, indent=2))
