"""Canonical scalar/tensor PPU modes during axisymmetric Bianchi I contraction."""
import json
import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import eval_legendre, h1vp, hankel1, roots_legendre

W = -0.0029
LAM = 3 * (1 - W)
FLUID = 1.5 * (1 + W)
R0, RF = 1e-22, 0.01
END = math.log(RF / R0) / LAM
KGRID = (0.05, 0.1, 0.25, 0.5)
X, WEIGHT = roots_legendre(12)
MU = np.r_[0, 1 / math.sqrt(2), 1, (X + 1) / 2]
IDENTITY = np.eye(3)


def shear_integral(r):
    return 2 / LAM * (math.asinh(math.sqrt(r)) - math.asinh(math.sqrt(R0)))


def coefficients(n, kf, mu, isotropic):
    r = 0 if isotropic else R0 * math.exp(LAM * n)
    u = math.sqrt(r / (1 + r))
    u_n = LAM / 2 * u * (1 - u*u)
    factor = 0 if isotropic else shear_integral(RF) - shear_integral(r)
    transverse = (1 - mu**2) * math.exp(-2 * factor)
    axial = mu**2 * math.exp(4 * factor)
    norm = transverse + axial
    m = axial / norm
    m_n = -6 * u * m * (1 - m)

    h = math.exp(FLUID * (n - END)) * math.sqrt(1 + r)
    h_rate = FLUID + LAM / 2 * u*u
    d_rate = h_rate - 1
    a = math.exp(END - n)
    d = a * h
    k_eta = kf * np.sqrt(norm)
    sk = u * (3*m - 1)
    sk_n = u_n * (3*m - 1) + 3*u*m_n
    t = 3 / math.sqrt(2) * u * (1 - m)
    t_n = 3 / math.sqrt(2) * (u_n*(1-m) - u*m_n)
    f = math.sqrt(3 * (1 + W) * (1 - u*u))
    f_n = -LAM / 2 * u*u * f
    denom = -2 - sk

    def pump_derivative(x, x_n):
        return x_n + (d_rate - 2) * x

    def quotient(numerator, numerator_n):
        return pump_derivative(numerator / denom, numerator_n / denom + numerator * sk_n / denom**2)

    scale_pump = 1 - d_rate
    potential_curvature = LAM / 2 * (2*h_rate + f_n/f)
    scalar = scale_pump - potential_curvature + quotient(2*f*f, 4*f*f_n)
    tensor_base = scale_pump + pump_derivative(sk, sk_n)
    plus = tensor_base + quotient(2*t*t, 4*t*t_n)
    cross = tensor_base + 2*t*t
    mixing = quotient(2*f*t, 2*(f_n*t + f*t_n))
    return d, d_rate, k_eta, sk, np.stack((scalar, plus, cross), axis=1), mixing


def solve(k, mu, *, isotropic=False, coupled=True, start=0, rtol=2e-10):
    d, _, k_start, sk, _, _ = coefficients(start, k, mu, isotropic)
    count = len(mu)
    size = count * 9
    amp = 1 / np.sqrt(2 * k_start)
    start_ratio = float(np.min(k_start/d))
    initial = np.broadcast_to(IDENTITY, (count, 3, 3))
    initial_d = (sk / 2 - 1j * k_start/d)[:, None, None] * initial

    def rhs(n, state):
        modes = state[:size].reshape(count, 3, 3)
        velocities = state[size:].reshape(count, 3, 3)
        d, d_rate, k_eta, _, pump, mixing = coefficients(n, k, mu, isotropic)
        accel = -d_rate * velocities + (pump - (k_eta/d)[:, None]**2)[:, :, None] * modes
        if coupled:
            accel[:, 0, :] += mixing[:, None] * modes[:, 1, :]
            accel[:, 1, :] += mixing[:, None] * modes[:, 0, :]
        return np.r_[velocities.ravel(), accel.ravel()]

    result = solve_ivp(rhs, (start, END), np.r_[initial.ravel(), initial_d.ravel()],
                       method="DOP853", rtol=rtol, atol=rtol/100)
    if not result.success:
        raise RuntimeError(result.message)
    endpoint = result.y[:, -1]
    modes = endpoint[:size].reshape(count, 3, 3) * amp[:, None, None]
    velocities = endpoint[size:].reshape(count, 3, 3) * amp[:, None, None]
    tdag = modes.conj().swapaxes(-1, -2)
    vdag = velocities.conj().swapaxes(-1, -2)
    d_end, *_ = coefficients(END, k, mu, isotropic)
    invariant = 1j * d_end * (tdag @ velocities - vdag @ modes)
    cov = modes @ tdag
    return modes, cov, float(np.max(abs(invariant - IDENTITY))), start_ratio


def exact_isotropic(k, start):
    p = 2 / (1 + 3*W)
    nu = p - .5
    d, _, _, _, _, _ = coefficients(start, k, np.zeros(1), True)
    tau = -p/d

    def basis(eta):
        amp = math.sqrt(-math.pi * eta) / 2
        v = amp * hankel1(nu, -k*eta)
        v_eta = v/(2*eta) - k*amp*h1vp(nu, -k*eta)
        return v, v_eta

    v, v_eta = basis(tau)
    state = 1/math.sqrt(2*k)
    c = np.linalg.solve([[v, v.conjugate()], [v_eta, v_eta.conjugate()]], [state, -1j*k*state])
    out = basis(-p)[0]
    return abs(c[0]*out + c[1]*out.conjugate())**2


def measure(k, start=0, rtol=2e-10):
    modes, cov, w_error, subhubble = solve(k, MU, start=start, rtol=rtol)
    _, null_cov, null_w, _ = solve(k, MU, coupled=False, start=start, rtol=rtol)
    _, iso_cov, iso_w, _ = solve(k, np.zeros(1), isotropic=True, start=start, rtol=rtol)
    d = np.real(np.diagonal(cov, axis1=-2, axis2=-1))
    null_d = np.real(np.diagonal(null_cov, axis1=-2, axis2=-1))
    iso_exact = exact_isotropic(k, start)
    ratio = d / iso_exact
    r_cross = np.real(cov[:, 0, 1]) / np.sqrt(d[:, 0]*d[:, 1])
    scalar_from_tensor = abs(modes[:, 0, 1])**2 / d[:, 0]
    angular_scalar = ratio[3:, 0]
    monopole = float((WEIGHT/2) @ angular_scalar)
    quadrupole = float(5 * ((WEIGHT/2) @ (angular_scalar * eval_legendre(2, MU[3:]))) / monopole)

    iso_error = float(np.max(abs(iso_cov[0]/iso_exact - IDENTITY)))
    assert iso_error < 2e-6
    assert max(w_error, null_w, iso_w) < 3e-6
    assert abs(r_cross[2]) < 1e-12 and abs(ratio[2, 1]-ratio[2, 2]) < 1e-12
    assert np.max(abs(cov[:, :2, 2])) == 0
    return {
        "canonical_Q_power_ratio_transverse_oblique_axial": ratio[:3, 0].tolist(),
        "canonical_plus_power_ratio_transverse_oblique_axial": ratio[:3, 1].tolist(),
        "canonical_cross_power_ratio_transverse_oblique_axial": ratio[:3, 2].tolist(),
        "normalized_scalar_plus_correlation_transverse_oblique_axial": r_cross[:3].tolist(),
        "scalar_output_fraction_from_initial_plus": scalar_from_tensor[:3].tolist(),
        "maximum_scalar_relative_change_with_mixing": float(np.max(abs(d[:, 0]/null_d[:, 0]-1))),
        "scalar_angle_average_ratio": monopole,
        "scalar_quadrupole_over_monopole": quadrupole,
        "isotropic_hankel_relative_error": iso_error,
        "wronskian_max_absolute_error": max(w_error, null_w, iso_w),
        "minimum_initial_K_over_h": subhubble,
    }


def main():
    rows = []
    for k in KGRID:
        ref = measure(k)
        early = measure(k, start=-2)
        refined = measure(k, rtol=5e-12)
        field = "canonical_Q_power_ratio_transverse_oblique_axial"
        errors = {}
        for key in (
            field, "normalized_scalar_plus_correlation_transverse_oblique_axial",
            "maximum_scalar_relative_change_with_mixing", "scalar_quadrupole_over_monopole",
        ):
            errors[key] = {
                "tolerance": float(np.max(abs(np.array(ref[key])-refined[key]))),
                "start": float(np.max(abs(np.array(ref[key])-early[key]))),
            }
            assert errors[key]["tolerance"] < 2e-6
            assert errors[key]["start"] < 2e-4
        rows.append({"K_f_over_isotropic_h_f": k, "result": ref, "numerical_difference": errors})
    print(json.dumps({"w": W, "initial_shear": R0, "final_shear": RF, "rows": rows}, indent=2))


if __name__ == "__main__":
    main()
