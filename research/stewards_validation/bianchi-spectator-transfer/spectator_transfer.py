"""Massless spectator modes at equal final physical wave number in Bianchi I."""
import json
import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import eval_legendre, hankel1, h1vp, roots_legendre

W = -0.0029
LAM = 3 * (1 - W)
FLUID_RATE = 1.5 * (1 + W)
INITIAL_SHEAR = 1e-22
FINAL_SHEAR = 0.01
END = math.log(FINAL_SHEAR / INITIAL_SHEAR) / LAM
ORIENTATION = np.array([-1.0, -1.0, 2.0])
WAVENUMBERS = (0.05, 0.1, 0.25, 0.5)
MU_GAUSS, WEIGHTS = roots_legendre(12)
MU = np.r_[0, 1, (MU_GAUSS + 1) / 2]


def shear_integral(r):
    return 2 / LAM * (math.asinh(math.sqrt(r)) - math.asinh(math.sqrt(INITIAL_SHEAR)))


def coefficients(n, k_final, mu, isotropic):
    r = 0 if isotropic else INITIAL_SHEAR * math.exp(LAM * n)
    h = math.exp(FLUID_RATE * (n - END)) * math.sqrt(1 + r)
    h_rate = FLUID_RATE + LAM / 2 * r / (1 + r)
    if isotropic:
        return h, h_rate, k_final * math.exp(n - END) * np.ones_like(mu), np.ones_like(mu)
    difference = shear_integral(FINAL_SHEAR) - shear_integral(r)
    across = (1 - mu**2) * math.exp(2 * ORIENTATION[0] * difference)
    along = mu**2 * math.exp(2 * ORIENTATION[2] * difference)
    norm = across + along
    projected_q = (ORIENTATION[0] * across + ORIENTATION[2] * along) / norm
    k_actual = k_final * math.exp(n - END) * np.sqrt(norm)
    return h, h_rate, k_actual, 1 - math.sqrt(r / (1 + r)) * projected_q


def solve(k_final, mu, isotropic=False, start=0, canonical=False, rtol=2e-10):
    h0, _, k0, k_rate = coefficients(start, k_final, mu, isotropic)
    a0 = math.exp(END - start)
    amp0 = 1 / np.sqrt(2 * a0**3 * k0)
    slope = (3 - k_rate) / 2 - 1j * k0 / h0
    modes = len(mu)
    initial = np.r_[np.ones(modes), slope - (1.5 if canonical else 0)]

    def rhs(n, state):
        h, h_rate, k_now, _ = coefficients(n, k_final, mu, isotropic)
        field, velocity = state[:modes], state[modes:]
        if canonical:
            return np.r_[velocity, -h_rate * velocity - ((k_now / h)**2 + 1.5 * h_rate - 2.25) * field]
        return np.r_[velocity, (3 - h_rate) * velocity - (k_now / h)**2 * field]

    result = solve_ivp(rhs, (start, END), initial, method="DOP853", rtol=rtol, atol=rtol / 100)
    if not result.success:
        raise RuntimeError(result.message)
    value, deriv = result.y[:modes, -1], result.y[modes:, -1]
    if canonical:
        value, deriv = a0**1.5 * value, a0**1.5 * (deriv + 1.5 * value)
    value, deriv = amp0 * value, amp0 * deriv
    end_h = 1 if isotropic else math.sqrt(1 + FINAL_SHEAR)
    wronskian = -2 * end_h * np.imag(np.conj(value) * deriv)
    return abs(value)**2, 2 * np.real(deriv / value), np.max(abs(wronskian - 1)), float(np.min(k0 / h0))


def isotropic_analytic(k, start):
    """Exact FLRW Hankel evolution from the identical finite-start data."""
    power = 2 / (1 + 3 * W)
    nu = power - 0.5
    h0, _, ks, krate = coefficients(start, k, np.zeros(1), True)
    k0 = ks[0]
    a0 = math.exp(END - start)
    eta0 = -power / (a0 * h0)
    amp0 = 1 / math.sqrt(2 * a0**3 * k0)
    field_deriv = ((3 - krate[0]) / 2 - 1j * k0 / h0) * amp0
    v0 = a0 * amp0
    v0_eta = a0**2 * h0 * (field_deriv - amp0)

    def basis(eta):
        scale = math.sqrt(-math.pi * eta) / 2
        value = scale * hankel1(nu, -k * eta)
        deriv = value / (2 * eta) - k * scale * h1vp(nu, -k * eta)
        return value, deriv

    v, dv = basis(eta0)
    a, b = np.linalg.solve([[v, v.conjugate()], [dv, dv.conjugate()]], [v0, v0_eta])
    end_v = basis(-power)[0]
    return abs(a * end_v + b * end_v.conjugate())**2


def compare(k, start, canonical=False, rtol=2e-10):
    anisotropic, growth, aw, start_ratio = solve(k, MU, start=start, canonical=canonical, rtol=rtol)
    reference, _, rw, _ = solve(k, np.zeros(1), isotropic=True, start=start,
                             canonical=canonical, rtol=rtol)
    ratios = anisotropic / reference[0]
    monopole = float((WEIGHTS / 2) @ ratios[2:])
    multipoles = {
        str(order): float((2 * order + 1) * ((WEIGHTS / 2) @ (
            ratios[2:] * eval_legendre(order, MU[2:])
        )) / monopole)
        for order in (2, 4)
    }
    return {
        "transverse_to_isotropic": float(ratios[0]),
        "axial_to_isotropic": float(ratios[1]),
        "monopole_to_isotropic": monopole,
        "axial_and_transverse_final_power_log_derivative": [float(growth[1]), float(growth[0])],
        "multipoles_relative_to_monopole": multipoles,
        "max_wronskian_error": float(max(aw, rw)),
        "isotropic_hankel_relative_error": float(abs(reference[0] / isotropic_analytic(k, start) - 1)),
        "minimum_initial_K_over_h": start_ratio,
    }


def main():
    rows = []
    for k in WAVENUMBERS:
        reference = compare(k, 0)
        independent_variable = compare(k, 0, canonical=True, rtol=5e-12)
        early_start = compare(k, -2)
        ratio_fields = ("transverse_to_isotropic", "axial_to_isotropic", "monopole_to_isotropic")
        solver_error = max(abs(reference[key] - independent_variable[key]) for key in ratio_fields)
        initialization_effect = max(abs(reference[key] - early_start[key]) for key in ratio_fields)
        assert solver_error < 2e-6
        assert max(value["max_wronskian_error"] for value in (reference, independent_variable, early_start)) < 2e-6
        assert max(value["isotropic_hankel_relative_error"] for value in (reference, independent_variable, early_start)) < 2e-6
        rows.append({
            "K_f_over_isotropic_h_f": k, "reference": reference,
            "canonical_crosscheck_max_absolute_ratio_delta": solver_error,
            "earlier_initialization": early_start,
            "earlier_initialization_max_absolute_ratio_delta": initialization_effect,
        })
    nu = 2 / (1 + 3 * W) - 0.5
    end_integral = shear_integral(FINAL_SHEAR)
    remapping = {
        "early_time_hankel_index": nu,
        "transverse": math.exp(-2 * nu * ORIENTATION[0] * end_integral),
        "axial": math.exp(-2 * nu * ORIENTATION[2] * end_integral),
    }
    print(json.dumps({"w": W, "r0": INITIAL_SHEAR, "r_final": FINAL_SHEAR,
                      "shear_orientation": ORIENTATION.tolist(), "remapping_check": remapping, "rows": rows}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
