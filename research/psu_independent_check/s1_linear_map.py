#!/usr/bin/env python3
"""
P-SU independent check, part 1: the LINEAR criterion.

Paper claim (Eq. 2):  delta N_c = zeta_f - (1/3) int_{t_i}^{t_f} (eps/c_s^2) zeta_dot dt
                               = zeta_f (1 - I/3)        on super-Hubble scales,
with I -> eps for a constant-eps growing mode (lambda = 1 - eps/3 = 1/2 for a
matter-like contraction) and I -> sqrt(eps_s eps_f) - eps_f for ultra-slow-roll.

Two computations that share no algebra with the paper are compared:

 (A) zeta directly: the linear comoving curvature perturbation obeys
        zeta'' + (3H + eps_dot/eps) zeta' + (k^2/a^2) zeta = 0     (' = d/dt)
     integrated numerically together with the background (Mukhanov-Sasaki
     equation, v = z zeta).  For constant eps the mode starts in the
     Bunch-Davies state deep inside the horizon and is validated against the
     exact Hankel solution.

 (B) delta N directly: at a super-Hubble time t_i the mode is expressed as
     flat-slice data (delta phi, delta pi) by the textbook linear gauge
     transformation, and each patch is then evolved with the NONLINEAR
     homogeneous FRW equations to the uniform-phi surface phi = phibar(t_f).
     delta N_c = N_phi delta phi + N_pi delta pi with the partial derivatives
     taken by finite differences of the nonlinear solution.  No shift, no
     threading identity, no I is used in (B).

The paper's formula is then tested as a prediction: ratio (B)/(A) against
1 - I/3 with I evaluated from the numerical mode of (A).
"""
import json, math, cmath
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import hankel1, h1vp


# ----------------------------------------------------------------- background
class Model:
    def __init__(self, V, dV, sgnH):
        self.V, self.dV, self.sgnH = V, dV, sgnH

    def H(self, phi, pi):
        return self.sgnH * math.sqrt((0.5 * pi * pi + self.V(phi)) / 3.0)


def rhs_full(t, y, m, k):
    """y = [phi, pi, lna, zr, zi, zdr, zdi, Jr, Ji];  J = int eps zeta_dot dt."""
    phi, pi, lna, zr, zi, zdr, zdi, Jr, Ji = y
    H = m.H(phi, pi)
    pidot = -3.0 * H * pi - m.dV(phi)
    Hdot = -0.5 * pi * pi
    eps = 0.5 * pi * pi / (H * H)
    dlneps = 2.0 * pidot / pi - 2.0 * Hdot / H
    k2a2 = k * k * math.exp(-2.0 * lna)
    fr = 3.0 * H + dlneps
    return [pi, pidot, H,
            zdr, zdi,
            -fr * zdr - k2a2 * zr, -fr * zdi - k2a2 * zi,
            eps * zdr, eps * zdi]


def efolds_to(m, phi_i, pi_i, phi_f, rtol=1e-13):
    def rhs(phi, y):
        N, pi = y
        H = m.H(phi, pi)
        return [H / pi, (-3.0 * H * pi - m.dV(phi)) / pi]
    sol = solve_ivp(rhs, (phi_i, phi_f), [0.0, pi_i], method="DOP853",
                    rtol=rtol, atol=1e-15)
    assert sol.success, sol.message
    return sol.y[0, -1]


def d1(fun, h):
    return (fun(-2 * h) - 8 * fun(-h) + 8 * fun(h) - fun(2 * h)) / (12 * h)


def deltaN_coeffs(m, phi_i, pi_i, phi_f, hphi, hpi):
    """N_phi and N_pi by finite differences of the nonlinear solution, with a
    step-halving error estimate."""
    out = []
    for s in (1.0, 0.5):
        Nphi = d1(lambda d: efolds_to(m, phi_i + d, pi_i, phi_f), s * hphi)
        Npi = d1(lambda d: efolds_to(m, phi_i, pi_i + d, phi_f), s * hpi)
        out.append((Nphi, Npi))
    err = max(abs(out[0][0] / out[1][0] - 1), abs(out[0][1] / out[1][1] - 1))
    return out[1][0], out[1][1], err


def flat_slice_data(m, phi, pi, zeta, zetadot):
    """Comoving-gauge (zeta, zeta_dot) -> flat-slice patch data (dphi, dpi).
    dphi = -(phidot/H) zeta ; lapse alpha = phidot dphi/(2H) (8piG=1);
    dpi = d(dphi)/dt - alpha*phidot  (proper-time momentum of the patch)."""
    H = m.H(phi, pi)
    pidot = -3.0 * H * pi - m.dV(phi)
    Hdot = -0.5 * pi * pi
    dphi = -(pi / H) * zeta
    ddphi = -(pi / H) * zetadot - (pidot / H - pi * Hdot / (H * H)) * zeta
    alpha = pi * dphi / (2.0 * H)
    return dphi, ddphi - alpha * pi


def compare(m, k, y_i, y_f, hphi, hpi):
    phi_i, pi_i = y_i[0], y_i[1]
    z_i, zd_i = complex(y_i[3], y_i[4]), complex(y_i[5], y_i[6])
    z_f = complex(y_f[3], y_f[4])
    J = complex(y_f[7] - y_i[7], y_f[8] - y_i[8])
    dphi, dpi = flat_slice_data(m, phi_i, pi_i, z_i, zd_i)
    Nphi, Npi, fd_err = deltaN_coeffs(m, phi_i, pi_i, y_f[0], hphi, hpi)
    dN = Nphi * dphi + Npi * dpi
    I = J / z_f
    pred = z_f - J / 3.0
    return dict(zeta_i=[z_i.real, z_i.imag], zeta_f=[z_f.real, z_f.imag],
                abs_zeta_f_over_zeta_i=abs(z_f / z_i) if abs(z_i) > 0 else None,
                deltaN_over_zeta_f=[(dN / z_f).real, (dN / z_f).imag],
                I=[I.real, I.imag],
                paper_pred_1_minus_I_over_3=[(1 - I / 3).real, (1 - I / 3).imag],
                rel_diff_deltaN_vs_paper=abs(dN - pred) / abs(pred),
                rel_diff_deltaN_vs_zeta=abs(dN - z_f) / abs(z_f),
                fd_err=fd_err)


# ------------------------------------------------------- constant-eps contraction
def const_eps_run(eps, x_i, growth, k=1.0, x_start=50.0, rtol=1e-12):
    """a = (-tau)^p, p = 1/(eps-1), tau<0 (contraction for eps>1).
    The scaling background is UNSTABLE in contraction (that instability is the
    growing mode), so the background used for the mode equation (A) is the
    exact analytic one; the nonlinear homogeneous evolution (B) only spans
    t_i -> t_f, where the amplification of round-off is `growth`."""
    p = 1.0 / (eps - 1.0)
    nu = abs(p - 0.5)
    x_f = x_i * growth ** (-1.0 / (2 * nu))      # zeta ~ tau^(-2 nu)
    c = math.sqrt(2 * eps)
    a = lambda tau: (-tau) ** p
    Hof = lambda tau: p / (tau * a(tau))

    def exact(tau):
        """exact Bunch-Davies zeta_k and d zeta/d tau"""
        C = math.sqrt(math.pi) / 2 / math.sqrt(2 * eps)
        w = -k * tau
        u = C * (-tau) ** (0.5 - p) * hankel1(nu, w)
        du = C * (-(0.5 - p) * (-tau) ** (-0.5 - p) * hankel1(nu, w)
                  - k * (-tau) ** (0.5 - p) * h1vp(nu, w))
        return u, du

    def rhs(tau, y):
        zr, zi, wr, wi, Jr, Ji = y              # w = d zeta / d tau ; J = int eps w dtau
        f = 2.0 * p / tau                       # 2 z'/z
        return [wr, wi, -f * wr - k * k * zr, -f * wi - k * k * zi, eps * wr, eps * wi]

    tau0, tau_i, tau_f = -x_start / k, -x_i / k, -x_f / k
    u0, du0 = exact(tau0)
    sc = abs(u0) * 1e-14
    sol = solve_ivp(rhs, (tau0, tau_f), [u0.real, u0.imag, du0.real, du0.imag, 0.0, 0.0],
                    method="DOP853", rtol=rtol, atol=[sc, sc, sc * k, sc * k, sc, sc],
                    t_eval=[tau_i, tau_f])
    assert sol.success, sol.message
    yi, yf = sol.y[:, 0], sol.y[:, 1]
    uf, _ = exact(tau_f)
    ode_err = abs(complex(yf[0], yf[1]) - uf) / abs(uf)
    # background at t_i (analytic scaling solution) and the nonlinear patch model
    H_i = Hof(tau_i)
    V0 = (3 - eps) * H_i * H_i
    m = Model(lambda ph: V0 * math.exp(-c * ph), lambda ph: -c * V0 * math.exp(-c * ph), -1)
    phi_f = c * p * math.log(tau_f / tau_i)      # dphi/dN = sqrt(2 eps), N = ln a
    y_i = [0.0, c * H_i, 0.0, yi[0], yi[1], yi[2] / a(tau_i), yi[3] / a(tau_i), yi[4], yi[5]]
    y_f = [phi_f, 0.0, 0.0, yf[0], yf[1], 0.0, 0.0, yf[4], yf[5]]
    r = compare(m, k, y_i, y_f, 1e-4 / growth, 1e-4 / growth * abs(c * H_i))
    r.update(eps=eps, x_i=x_i, x_f=x_f, growth=growth, mode_ode_vs_hankel=ode_err,
             lambda_paper=1 - eps / 3)
    return r


# ----------------------------------------------------------------- USR control
def usr_run(eps_s, dN, kaH, data, rtol=1e-12):
    V0 = 3.0
    m = Model(lambda ph: V0, lambda ph: 0.0, +1)
    pi_i = -math.sqrt(2 * eps_s * V0 / (3 - eps_s))
    H_i = m.H(0.0, pi_i)
    k = kaH * H_i                      # a_i = 1
    z0, zd0 = data
    y0 = [0.0, pi_i, 0.0, z0, 0.0, zd0 * H_i, 0.0, 0.0, 0.0]
    # integrate until lna = dN
    ev = lambda t, y, m, k: y[2] - dN
    ev.terminal = True
    sol = solve_ivp(rhs_full, (0.0, 10 * dN / H_i), y0, args=(m, k), method="DOP853",
                    rtol=rtol, atol=1e-14, events=ev)
    assert sol.success and sol.t_events[0].size == 1
    y_f = sol.y[:, -1]
    eps_f = 0.5 * y_f[1] ** 2 / m.H(y_f[0], y_f[1]) ** 2
    # FD steps must be small against the field distance left at the end of USR
    left = abs(y_f[1]) / (3.0 * m.H(y_f[0], y_f[1]))
    r = compare(m, k, np.array(y0), y_f, 2e-2 * left, 2e-2 * abs(y_f[1]))
    r.update(eps_s=eps_s, eps_f=eps_f, dN=dN, k_over_aH_initial=kaH, data=list(data),
             I_paper_closed_form=math.sqrt(eps_s * eps_f) - eps_f,
             I_closed_form_zeta_i_zero=math.sqrt(eps_s * eps_f))
    return r


def main():
    res = {"constant_eps": [], "usr": []}
    print("== constant-eps contraction, Bunch-Davies mode; t_i at k|tau|=x_i, t_f at x_f ==")
    print(" eps    x_i     x_f    |zf/zi|   dN/zeta_f (re)   1-I/3 (re)   1-eps/3   |dN-pred|/|pred|  ode-err  fd-err")
    for eps in (1.2, 1.5, 2.0, 2.5):
        for x_i, growth in ((1e-1, 1e4), (1e-2, 1e2), (1e-2, 1e4), (1e-2, 1e6), (1e-3, 1e4)):
            if eps == 2.5 and growth > 1e4:
                continue
            r = const_eps_run(eps, x_i, growth)
            res["constant_eps"].append(r)
            print(" %.2f  %.0e  %.1e  %.2e  %+.8f   %+.8f  %.6f   %.2e        %.1e  %.1e" % (
                eps, x_i, r["x_f"], r["abs_zeta_f_over_zeta_i"], r["deltaN_over_zeta_f"][0],
                r["paper_pred_1_minus_I_over_3"][0], 1 - eps / 3,
                r["rel_diff_deltaN_vs_paper"], r["mode_ode_vs_hankel"], r["fd_err"]))
    print("\n== USR control (V=const, expanding). data=(zeta_i, zeta_dot_i/H_i) ==")
    print(" eps_s   dN   k/aH   data     dN/zeta_f      1-I/3        I(num)      I closed-form   |dN-pred|/|pred|  |dN-zeta|/|zeta|  fd-err")
    for eps_s in (1e-3, 0.1, 0.5, 1.5):
        for dN in (1.0, 3.0):
            for kaH in (1e-3, 1e-1):
                for data in ((0.0, 1.0), (1.0, 3.0)):
                    r = usr_run(eps_s, dN, kaH, data)
                    res["usr"].append(r)
                    cf = r["I_closed_form_zeta_i_zero"] if data[0] == 0 else r["I_paper_closed_form"]
                    print(" %.1e  %.0f  %.0e  %s  %+.8f  %+.8f  %+.3e  %+.3e   %.2e   %.2e   %.1e" % (
                        eps_s, dN, kaH, data, r["deltaN_over_zeta_f"][0],
                        r["paper_pred_1_minus_I_over_3"][0], r["I"][0], cf,
                        r["rel_diff_deltaN_vs_paper"], r["rel_diff_deltaN_vs_zeta"], r["fd_err"]))
    with open("results/s1_linear_map.json", "w") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main()
