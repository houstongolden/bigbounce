"""Local endpoint comparison in the frozen axial oscillator, across both harmonics."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

root = Path(__file__).resolve().parents[3]
paper = root / "papers/cubic-boundary-response"
sys.path.insert(0, str(paper / "code"))
from axial_cubic import local_terms
from axial_dhost import COEFFICIENTS, density, integrate, rhs

archive = json.loads((paper / "data/transport-replay.json").read_text())
gain = json.loads((root / "research/stewards_validation/cubic-boundary-gain/receipt.json").read_text())
gain_zero = gain["first_coordinate_zero"]["k_over_reference_k"]
anchor, entry, k = (archive[key] for key in ("reference_phi", "early_phi", "fixed_k"))
profiles = COEFFICIENTS["x3"]


def mismatch(seed):
    h, y, shear, *_ = integrate(seed)(anchor)
    return 3 * shear**2 / density(anchor, h, y) - 0.01


seed = brentq(mismatch, 0, 1e-5, xtol=5e-17)
initial_velocity = float(integrate(seed)(0)[1])


def flow(field, state):
    h, y, shear, *_ = state
    return np.array((*rhs(field, h, y, shear), 1, h, h + 2 * shear)) / y


def evaluate(method, step):
    background = solve_ivp(
        flow, (0, -0.42), [0, initial_velocity, seed, 0, 0, 0], method=method,
        rtol=1e-13, atol=[1e-17, 1e-17, 1e-18, 1e-13, 1e-15, 1e-15], dense_output=True,
    )
    if not background.success:
        raise RuntimeError(background.message)

    def state(field):
        return background.sol(field)[:5]

    def axis(field):
        return background.sol(field)[5]

    def f(field, mode):
        h, y, shear, *_ = state(field)
        h_dot = rhs(field, h, y, shear)[0]
        terms = local_terms(state, axis, field, profiles)
        return terms[4] * (mode * k)**2 * terms[6] - 1.5 * h_dot - 2.25 * h**2

    def endpoint_f(field, mode, order):
        center = f(field, mode)
        if order == 0 or center <= 0:
            return center
        plus_two, plus_one = f(field + 2 * step, mode), f(field + step, mode)
        minus_two, minus_one = f(field - 2 * step, mode), f(field - step, mode)
        first = (-plus_two + 8 * plus_one - 8 * minus_one + minus_two) / (12 * step)
        second = (-plus_two + 16 * plus_one - 30 * center + 16 * minus_one - minus_two) / (12 * step**2)
        h, y, shear, *_ = state(field)
        y_dot = rhs(field, h, y, shear)[1]
        f_dot = y * first
        f_ddot = y*y * second + y_dot * first
        return center - f_ddot / (4 * center) + 5 * f_dot**2 / (16 * center**2)

    def endpoint(field, mode, order):
        squared = endpoint_f(field, mode, order)
        if not np.isfinite(squared) or squared <= 0:
            return None, squared
        frequency = np.sqrt(squared)
        if order == 0:
            return (frequency, 0.), squared
        plus = endpoint_f(field + step, mode, order)
        minus = endpoint_f(field - step, mode, order)
        velocity = state(field)[1]
        if not all(np.isfinite(value) and value > 0 for value in (plus, minus, velocity)):
            return None, squared
        plus_two = endpoint_f(field + 2 * step, mode, order)
        minus_two = endpoint_f(field - 2 * step, mode, order)
        if not all(np.isfinite(value) and value > 0 for value in (plus_two, minus_two)):
            return None, squared
        derivative = velocity * (-plus_two + 8 * plus - 8 * minus + minus_two) / (24 * step * frequency)
        return (frequency, -derivative / (2 * frequency)), squared

    def transport(mode, start, order):
        source, source_squared = endpoint(start, mode, order)
        target, target_squared = endpoint(entry, mode, order)
        result = {"start": float(start), "order": order, "start_frequency_squared": float(source_squared),
                  "entry_frequency_squared": float(target_squared)}
        if source is None or target is None:
            return {**result, "status": "invalid endpoint frequency or derivative stencil"}
        initial_omega, initial_slope = source
        final_omega, final_slope = target

        def equation(field, vector):
            q_real, p_real, q_imag, p_imag = vector
            omega_squared = f(field, mode)
            factor = -omega_squared / initial_omega
            return np.array([initial_omega * p_real, factor * q_real,
                             initial_omega * p_imag, factor * q_imag]) / state(field)[1]

        wave = solve_ivp(equation, (start, entry), [1, initial_slope / initial_omega, 0, -1],
                         method=method, rtol=1e-11, atol=1e-13)
        if not wave.success:
            raise RuntimeError(wave.message)
        q_r, p_r, q_i, p_i = wave.y[:, -1]
        q = complex(q_r, q_i) / np.sqrt(2 * initial_omega)
        p = complex(p_r, p_i) * initial_omega / np.sqrt(2 * initial_omega)
        u = 1 / np.sqrt(2 * final_omega)
        u_dot = complex(final_slope, -final_omega) * u
        alpha = -1j * (u_dot.conjugate() * q - u * p)
        beta = -1j * (u * p - u_dot * q)
        return {**result, "status": "computed", "abs_beta_squared": float(abs(beta)**2),
                "wronskian_error": float(abs(abs(alpha)**2 - abs(beta)**2 - 1))}

    turnaround = brentq(lambda field: state(field)[0], -0.42, -0.28, xtol=1e-14)
    modes = {
        "reference": 1,
        "43.5x": 43.50545569,
        "gain zero fundamental": gain_zero,
        "128x": 128.03002614,
        "gain zero third harmonic": 3 * gain_zero,
        "below nominal cycle": 0.9 * 421.62222576,
        "nominal cycle": 421.62222576,
        "above nominal cycle": 1.1 * 421.62222576,
    }
    starts = (turnaround + 1e-6, turnaround + 1e-2, -0.40)
    return {"method": method, "field_derivative_step": step, "phase_entry": entry,
            "modes": {name: {"ratio": value, "matches": [
                transport(value, start, order) for start in starts for order in (0, 2)
            ]} for name, value in modes.items()}}


if __name__ == "__main__":
    settings = [("DOP853", 0.0008), ("Radau", 0.0008), ("DOP853", 0.0004), ("Radau", 0.0004)]
    print(json.dumps([evaluate(method, step) for method, step in settings], indent=2, allow_nan=False))
