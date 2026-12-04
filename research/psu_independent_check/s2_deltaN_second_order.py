#!/usr/bin/env python3
"""
P-SU independent check, part 2: the separate-universe (delta-N) non-linearity
parameter computed from the fully NONLINEAR homogeneous field equations.

Nothing here uses perturbation theory, the ADM shift, or any repo script.
Each "separate universe" is a flat FRW patch obeying

    dN/dphi  = H / pi
    dpi/dphi = (-3 H pi - V'(phi)) / pi
    3 H^2    = pi^2/2 + V(phi)          (8 pi G = 1; sign of H chosen)

integrated from the initial slice (phi_i, pi_i + delta) to the final
uniform-phi surface phi = phi_f.  N(delta) is expanded as
N = N0 + N1 delta + N2 delta^2/2 and

    f_deltaN = (5/6) N2 / N1^2 .

Cases
  * constant-eps contraction, V = V0 exp(-c phi), c = sqrt(2 eps):
    perturb the momentum at fixed phi (zeta = 0 initial slice, pure growing
    mode).  Paper claim: f_deltaN^init = -5 for every constant eps.
  * ultra-slow-roll control, V = const, expanding: perturb phi at fixed pi
    (Namjoo-Firouzjahi-Sasaki).  Literature value: +5/2.

Derivatives are taken by central finite differences of the nonlinear solution
at several step sizes with Richardson extrapolation; the spread across step
sizes and ODE tolerances is the reported numerical error.
"""
import json, sys, math
import numpy as np
from scipy.integrate import solve_ivp


def make_rhs(V, dV, sgnH):
    def rhs(phi, y):
        N, pi = y
        H = sgnH * math.sqrt((0.5 * pi * pi + V(phi)) / 3.0)
        return [H / pi, (-3.0 * H * pi - dV(phi)) / pi]
    return rhs


def efolds(V, dV, sgnH, phi_i, pi_i, phi_f, rtol=1e-13):
    sol = solve_ivp(make_rhs(V, dV, sgnH), (phi_i, phi_f), [0.0, pi_i],
                    method="DOP853", rtol=rtol, atol=1e-15)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.y[0, -1]


def derivs(fun, h):
    """4th-order central first and second derivatives of fun at 0."""
    fm2, fm1, f0, fp1, fp2 = fun(-2 * h), fun(-h), fun(0.0), fun(h), fun(2 * h)
    d1 = (fm2 - 8 * fm1 + 8 * fp1 - fp2) / (12 * h)
    d2 = (-fm2 + 16 * fm1 - 30 * f0 + 16 * fp1 - fp2) / (12 * h * h)
    return d1, d2


def const_eps_case(eps, dN_total, rtol=1e-13, hs=(4e-3, 2e-3, 1e-3)):
    """Contraction by |dN_total| e-folds on V0 exp(-c phi)."""
    c = math.sqrt(2 * eps)
    Hi = -1.0
    V0 = (3 - eps) * Hi * Hi
    V = lambda p: V0 * math.exp(-c * p)
    dV = lambda p: -c * V0 * math.exp(-c * p)
    pi_i = c * Hi                      # scaling solution: phidot = sqrt(2eps) H
    phi_f = c * (-abs(dN_total))       # dphi/dN = sqrt(2 eps), N decreases
    # growth of the off-scaling perturbation over the run
    growth = math.exp((3 - eps) * abs(dN_total))
    out = []
    for h in hs:
        step = h / growth * abs(pi_i)  # keep the FINAL perturbation ~ h
        f = lambda d: efolds(V, dV, -1, 0.0, pi_i + d, phi_f, rtol)
        d1, d2 = derivs(f, step)
        out.append((5.0 / 6.0) * d2 / d1 ** 2)
    N0 = efolds(V, dV, -1, 0.0, pi_i, phi_f, rtol)
    return dict(eps=eps, dN_background=N0, f_by_step=out, f=out[-1],
                step_spread=max(out) - min(out))


def usr_case(eps_s, dN_total, rtol=1e-13, hs=(4e-3, 2e-3, 1e-3)):
    """V = const, expanding.  Perturb phi_i at fixed pi_i; end at fixed phi_f."""
    V0 = 3.0
    V = lambda p: V0
    dV = lambda p: 0.0
    # eps = pi^2/(2H^2), 3H^2 = pi^2/2 + V0  ->  pi^2 = 2 eps V0/(3-eps)
    pi_i = -math.sqrt(2 * eps_s * V0 / (3 - eps_s))
    # find phi_f reached after dN_total e-folds on the background
    rhsN = lambda N, y: [y[1] / math.sqrt((0.5 * y[1] ** 2 + V0) / 3.0), -3.0 * y[1]]
    bg = solve_ivp(rhsN, (0.0, dN_total), [0.0, pi_i], method="DOP853",
                   rtol=1e-13, atol=1e-15)
    phi_f = bg.y[0, -1]
    eps_f = 0.5 * bg.y[1, -1] ** 2 / ((0.5 * bg.y[1, -1] ** 2 + V0) / 3.0)
    out = []
    for h in hs:
        step = h * abs(phi_f) * math.exp(-3 * dN_total)
        f = lambda d: efolds(V, dV, +1, d, pi_i, phi_f, rtol)
        d1, d2 = derivs(f, step)
        out.append((5.0 / 6.0) * d2 / d1 ** 2)
    return dict(eps_s=eps_s, eps_f=eps_f, dN=dN_total, f_by_step=out, f=out[-1],
                step_spread=max(out) - min(out))


def main():
    res = {"constant_eps_contraction": [], "usr_control": [], "tolerance_check": []}
    print("== constant-eps contraction: f_deltaN = (5/6) N_pipi / N_pi^2 ==")
    print(" eps   |dN|   growth      f_deltaN        f+5        step-spread")
    res["extrapolated"] = []
    for eps in (1.2, 1.5, 2.0, 2.5):
        rows = []
        # run lengths chosen so the off-scaling growth reaches ~1e2 .. 1e4
        for G in (1e1, 1e2, 1e3, 1e4):
            dN = math.log(G) / (3 - eps)
            r = const_eps_case(eps, dN)
            r["growth"] = G
            r["dN"] = dN
            rows.append(r)
            res["constant_eps_contraction"].append(r)
            print(" %.2f  %5.2f  %9.3e  %+.9f  %+.3e  %.1e" %
                  (eps, dN, G, r["f"], r["f"] + 5, r["step_spread"]))
        # the finite-duration correction is exactly ~ 1/growth: remove it
        f_inf = (rows[-1]["f"] * rows[-1]["growth"] - rows[-2]["f"] * rows[-2]["growth"]) / \
                (rows[-1]["growth"] - rows[-2]["growth"])
        res["extrapolated"].append(dict(eps=eps, f_inf=f_inf))
        print("        late-time limit (1/growth removed): f_deltaN = %+.8f   [paper -5]" % f_inf)
    print("\n== ODE-tolerance check (eps=3/2, growth 1e3) ==")
    for rtol in (1e-10, 1e-11, 1e-12, 1e-13):
        r = const_eps_case(1.5, math.log(1e3) / 1.5, rtol=rtol)
        res["tolerance_check"].append(dict(rtol=rtol, f=r["f"]))
        print(" rtol=%.0e  f=%+.10f" % (rtol, r["f"]))
    print("\n== USR control (V=const): f_deltaN = (5/6) N_phiphi / N_phi^2, expect +5/2 ==")
    for eps_s in (1e-6, 1e-3, 1e-1):
        for dN in (1.0, 2.0, 3.0):
            r = usr_case(eps_s, dN)
            res["usr_control"].append(r)
            print(" eps_s=%.0e dN=%.1f eps_f=%.2e  f=%+.8f  f-5/2=%+.2e" %
                  (eps_s, dN, r["eps_f"], r["f"], r["f"] - 2.5))
    with open("results/s2_deltaN_second_order.json", "w") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main()
