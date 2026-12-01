#!/usr/bin/env python3
"""Row 24: raw-ADM cubic in-in integral through a SMOOTH zero of Hdot (LQC effective dust, poly).

Reuses, unmodified, the committed raw ADM cubic kernel and the dust-contraction contour of
`../lane9b2_s2_rawadm/lane9b2_s2_rawadm.py` (184-term K3(a, H, Hdot; zeta, zetadot, N1, psi)).

What is new here is only the chart and the treatment of the crossing.

Chart.  Bardeen variables in cosmic time, (Phi, P, zeta) with P = psi = (Phidot + H Phi)/Hdot:
    Phidot  = Hdot P - H Phi
    Pdot    = -(1 + k^2/(a^2 Hdot)) Phi
    zetadot =  k^2 H Phi/(a^2 Hdot)            (zeta = Phi - H P; carried to avoid the cancellation)
    N1 = zetadot/H = k^2 Phi/(a^2 Hdot),   psi = -zeta/H - a^2 eps zetadot/k^2 = P     (identities)
The system and the kernel legs are regular at H = 0.  The only singular coefficient is 1/Hdot.

Crossing (simple zero of Hdot at w_c, u = w - w_c).  Every solution is y = F(u) + G(u) ln|u| with F, G
analytic.  F and G are obtained WITHOUT a series, from the monodromy of the linear system on a circle
|u| = r in the complex plane.  The linear continuation is the one-parameter family
    y(right) = F + G (ln|u| + nu'),      nu' = 0  <=>  principal value (the paper's member).
The cubic integrand is sum_m ln^m|u| G_m(u) with G_m meromorphic.  Its Laurent coefficients are taken on
the same circle (FFT), and the integral over |u| < r is evaluated in closed form as a Hadamard finite
part: excise (-delta, +delta e^{-nu'}) (the excision on which zeta is continuous), discard the terms
delta^{-n} ln^j delta (n >= 1), let delta -> 0.  For nu' = 0 this is the symmetric finite part.
Nothing here is tuned to any target value.
"""
import os, sys, json, time
from math import factorial
import numpy as np
from scipy.integrate import solve_ivp, simpson, quad
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lane9b2_s2_rawadm"))
import lane9b2_s2_rawadm as L9  # noqa: E402

SQ3 = np.sqrt(3.0)
SQUEEZE = 0.02
RTOL = 1e-12
_GLX, _GLW = np.polynomial.legendre.leggauss(12)
COMBOS = [(s1, s2, s3) for s1 in (0, 1) for s2 in (0, 1) for s3 in (0, 1)]
LNODES = np.array([-1.0, 0.0, 1.0, 2.0])
VINV = np.linalg.inv(np.vander(LNODES, 4, increasing=True))


# =============================================================================== backgrounds
class SharpQuintin:
    """The committed Quintin-type background (Hdot jumps at |t| = tm).  Native variable: cosmic time."""
    name, nb = "quintin", 0

    def __init__(self):
        self.q = L9.Quintin(1.0)
        self.eta_B, self.tm = self.q.eta_B, self.q.tm
        self.A, self.w_match = self.q.A, -self.q.tm
        self.em0 = float(self.q.eta_m(-self.q.tm))
        self.b_match = np.zeros(0)
        self.match_region = "c"

    def funcs(self, t, b, region):
        q = self.q
        if region == "w":
            return np.exp(q.Ups * t * t / 2), q.Ups * t, q.Ups + 0 * t, 1.0 + 0 * t
        H = 2.0 / (3.0 * t)
        return q.am * (np.abs(t) / q.tm) ** (2.0 / 3.0), H, -1.5 * H * H, 1.0 + 0 * t

    def w_star(self, fac):
        return float(self.q.t_of_eta(fac * self.eta_B))

    def plan(self, fac, r_fac=1.0):
        return [("seg", self.tm, "w"), ("seg", self.w_star(fac), "e")]

    def edges(self, w0, w1, hfac, region):
        return _edges(w0, w1, lambda t: hfac * 0.04 * max(self.tm, abs(t)))


class SmoothQuintin:
    """Quintin-type background with the Hdot jump replaced by a smooth transition of half-width d:
        Hdot = s(t) Ups - (3/2)(1 - s(t)) H^2,   s = [tanh((t+tm)/d) - tanh((t-tm)/d)]/2,
    started on the exact dust branch.  Hdot now has a SIMPLE ZERO near each |t| = tm, so the cubic
    integral needs the finite part; d -> 0 must return the sharp-background value (gate)."""
    nb = 2

    def __init__(self, d, sym=False):
        self.q = L9.Quintin(1.0)
        self.d, self.tm, self.eta_B, self.A = float(d), self.q.tm, self.q.eta_B, self.q.A
        self.name = "quintin_smooth%s_d%g" % ("_sym" if sym else "", d)
        self.w_match = -self.tm - 18.0 * d
        self.match_region = None
        t_end = self.tm + 18.0 * d
        if sym:
            # time-symmetric variant: H(0) = 0 imposed, integrated outwards; the dust tails then carry a
            # time offset, so A and eta_m at the match point are read off the solution (a H = 2/eta_m).
            back = solve_ivp(lambda t, b: [b[1], self._Hd(t, b[1])], (0.0, self.w_match), [0.0, 0.0],
                             rtol=1e-13, atol=1e-15, method="DOP853")
            self.b_match = back.y[:, -1].copy()
            a0, H0 = float(np.exp(self.b_match[0])), float(self.b_match[1])
            self.em0 = 2.0 / (a0 * H0)
            self.A = a0 / self.em0**2
        else:
            self.em0 = float(self.q.eta_m(self.w_match))
            self.b_match = np.array([np.log(float(self.q.a(self.w_match))), float(self.q.H(self.w_match))])
        sol = solve_ivp(lambda t, b: [b[1], self._Hd(t, b[1])], (self.w_match, t_end), self.b_match,
                        rtol=1e-13, atol=1e-15, method="DOP853", dense_output=True)
        f = lambda t: self._Hd(t, sol.sol(t)[1])
        self.wc = [brentq(f, -self.tm - 4 * d, -self.tm + 4 * d, xtol=1e-15),
                   brentq(f, self.tm - 4 * d, self.tm + 4 * d, xtol=1e-15)]

    def _s(self, t):
        return 0.5 * (np.tanh((t + self.tm) / self.d) - np.tanh((t - self.tm) / self.d))

    def _Hd(self, t, H):
        s = self._s(t)
        return s * self.q.Ups - 1.5 * (1 - s) * H * H

    def funcs(self, t, b, region):
        return np.exp(b[0]), b[1], self._Hd(t, b[1]), 1.0 + 0 * t

    def brhs(self, t, b, region):
        return [b[1], self._Hd(t, b[1])]

    def w_star(self, fac):
        return float(self.q.t_of_eta(fac * self.eta_B))

    def plan(self, fac, r_fac=1.0):
        r = 0.6 * self.d * r_fac
        return [("seg", self.wc[0] - r, None), ("cross", self.wc[0], r), ("seg", self.wc[1] - r, None),
                ("cross", self.wc[1], r), ("seg", self.w_star(fac), None)]

    def edges(self, w0, w1, hfac, region):
        def h(t):
            dist = min(abs(t - self.tm), abs(t + self.tm))
            return hfac * min(0.04 * max(self.tm, abs(t)), max(self.d / 4.0, 0.25 * dist))
        return _edges(w0, w1, h)


class LQC:
    """LQC effective dust, rho_c = 1: a = (1 + 3t^2/4)^(1/3), H = (t/2)/(1 + 3t^2/4),
    Hdot = (1/2)(1 - 3t^2/4)/(1 + 3t^2/4)^2 [= -x(1-2x)/2, x = rho/rho_c = 1/(1 + 3t^2/4)].
    Simple zeros of Hdot at t = +-2/sqrt(3).  Native variable: cosmic time.  Dust tail a -> A eta_m^2, A = 1/12."""
    name, nb = "lqc", 0

    def __init__(self, t_match=2000.0):
        self.wc = [-2.0 / SQ3, 2.0 / SQ3]
        self.eta_B = float(quad(lambda t: (1 + 0.75 * t * t) ** (-1.0 / 3.0), 0, self.wc[1], epsabs=1e-14, epsrel=1e-14)[0])
        self.A, self.w_match = 1.0 / 12.0, -float(t_match)
        self.em0 = -float(np.sqrt((1 + 0.75 * t_match**2) ** (1.0 / 3.0) / self.A))
        self.b_match, self.match_region = np.zeros(0), None

    def funcs(self, t, b, region):
        g = 1 + 0.75 * t * t
        return g ** (1.0 / 3.0), 0.5 * t / g, 0.5 * (1 - 0.75 * t * t) / g**2, 1.0 + 0 * t

    def eta(self, t):
        return float(quad(lambda s: (1 + 0.75 * s * s) ** (-1.0 / 3.0), 0, t, epsabs=1e-13, epsrel=1e-13, limit=400)[0])

    def w_star(self, fac):
        return float(brentq(lambda t: self.eta(t) - fac * self.eta_B, self.wc[1], 1e9, xtol=1e-12, rtol=1e-13))

    def plan(self, fac, r_fac=1.0):
        r = 0.35 * r_fac
        return [("seg", self.wc[0] - r, None), ("cross", self.wc[0], r), ("seg", self.wc[1] - r, None),
                ("cross", self.wc[1], r), ("seg", self.w_star(fac), None)]

    def edges(self, w0, w1, hfac, region):
        return _edges(w0, w1, lambda t: hfac * 0.04 * max(1.0, abs(t)))


class Poly:
    """poly: a = 1 + eta^2.  Native variable w with eta = w + kappa w^3 (kappa = 0: w = eta; kappa != 0 is
    the reparametrisation gate).  H = 2 eta/a^2, Hdot = 2(1 - 3 eta^2)/a^4, dt = a d eta.
    Simple zeros of Hdot at eta = +-1/sqrt(3) = +-eta_B.  Dust tail a -> eta^2 (A = 1)."""
    nb = 0

    def __init__(self, match_fac=400.0, kappa=0.0):
        self.kappa, self.eta_B, self.A = float(kappa), 1.0 / SQ3, 1.0
        self.name = "poly" if kappa == 0 else "poly_warp%g" % kappa
        self.wc = [self._w_of_eta(-self.eta_B), self._w_of_eta(self.eta_B)]
        eta_m = -match_fac * self.eta_B
        self.w_match = self._w_of_eta(eta_m)
        self.em0 = -float(np.sqrt(1 + eta_m**2))
        self.b_match, self.match_region = np.zeros(0), None

    def _w_of_eta(self, e):
        if self.kappa == 0:
            return float(e)
        return float(brentq(lambda w: w + self.kappa * w**3 - e, -abs(e) - 1, abs(e) + 1, xtol=1e-15, rtol=1e-15))

    def funcs(self, w, b, region):
        e = w + self.kappa * w**3
        a = 1 + e * e
        return a, 2 * e / a**2, 2 * (1 - 3 * e * e) / a**4, a * (1 + 3 * self.kappa * w * w)

    def w_star(self, fac):
        return self._w_of_eta(fac * self.eta_B)

    def plan(self, fac, r_fac=1.0):
        r = 0.2 * r_fac
        return [("seg", self.wc[0] - r, None), ("cross", self.wc[0], r), ("seg", self.wc[1] - r, None),
                ("cross", self.wc[1], r), ("seg", self.w_star(fac), None)]

    def edges(self, w0, w1, hfac, region):
        return _edges(w0, w1, lambda w: hfac * 0.04 * max(0.5, abs(w)) / (1 + 3 * self.kappa * w * w) ** 0.5)


def _edges(w0, w1, h):
    e = [w0]
    while e[-1] < w1 - 1e-14:
        e.append(min(w1, e[-1] + h(e[-1])))
    if len(e) > 2 and (e[-1] - e[-2]) < 0.2 * (e[-2] - e[-3]):
        e.pop(-2)
    return np.array(e)


# =============================================================================== mode system
def make_rhs(bg, kvec, region, path=None):
    """path = None: real native variable.  path = (wc, r): w = wc + r e^{i theta}, d/dtheta."""
    nb, k2 = bg.nb, np.asarray(kvec, dtype=float) ** 2

    def rhs(s, y):
        if path is None:
            w, dw = s, 1.0
        else:
            ph = path[1] * np.exp(1j * s)
            w, dw = path[0] + ph, 1j * ph
        b = y[:nb]
        a, H, Hd, J = bg.funcs(w, b, region)
        out = np.empty_like(y)
        if nb:
            out[:nb] = dw * J * np.asarray(bg.brhs(w, b, region))
        m = y[nb:].reshape(-1, 3)
        q = k2 / (a * a * Hd)
        o = np.empty_like(m)
        o[:, 0] = Hd * m[:, 1] - H * m[:, 0]
        o[:, 1] = -(1 + q) * m[:, 0]
        o[:, 2] = q * H * m[:, 0]
        out[nb:] = (dw * J * o).ravel()
        return out
    return rhs


def _atol(y0, nb):
    m = np.abs(np.asarray(y0[nb:])).reshape(-1, 3)
    at = np.maximum(1e-13 * m, 1e-19 * m.max(axis=1, keepdims=True)).ravel()
    return np.concatenate([np.full(nb, 1e-14), at])


def dust_ic(bg, k):
    """Real basis (b1, b2) of the dust adiabatic vacuum, u = (b1 - i b2)/sqrt(2k), as (Phi, P, zeta) at the
    match point (zeta, zeta' from the exact dust basis; Phi, P from the identities with the actual a, H, Hdot)."""
    g1, g2, dg1, dg2 = L9.matter_real_basis(k, np.array([bg.em0]))
    a_d = bg.A * bg.em0**2
    z, dz = SQ3 * a_d, SQ3 * 2 * bg.A * bg.em0
    a, H, Hd, J = [float(np.real(v)) for v in bg.funcs(bg.w_match, bg.b_match, bg.match_region)]
    out = []
    for g, dg in ((g1[0], dg1[0]), (g2[0], dg2[0])):
        zeta = g / z
        zdot = (dg * z - g * dz) / z**2 / a_d
        Phi = a * a * Hd * zdot / (k * k * H)
        out.append(np.array([Phi, (Phi - zeta) / H, zeta]))
    return out


def contour_integral(bg, K3f, kv, ks, delta=0.15, npts=120001):
    """Dust contraction from the adiabatic vacuum to the match point (verbatim lane 9b-2 contour)."""
    em0 = bg.em0
    Lc = 70.0 / (sum(ks) * delta)
    s = -np.concatenate([[0.0], np.geomspace(1e-6 * abs(em0), Lc, npts - 1)])[::-1]
    em = em0 + s * (1 - 1j * delta)
    a, H = bg.A * em**2, 2.0 / (bg.A * em**3)
    Hd = -1.5 * H**2
    z, dz = SQ3 * a, SQ3 * 2 * bg.A * em
    ZD = []
    for kk in ks:
        vb, dvb = L9.matter_mode(kk, em, 0.0, 1.0)
        ZD.append((vb / z, (dvb * z - vb * dz) / z**2 / a))
    legs = L9.onshell_legs(ZD, kv, a, H, Hd, 1.5)
    Kc = L9.kernel_values(K3f, kv, a, H, Hd, legs) * a * (1 - 1j * delta)
    return simpson(np.real(Kc), x=s) + 1j * simpson(np.imag(Kc), x=s)


def kernel_on(K3f, kv, ks, a, H, Hd, sols):
    """sols[j] = (Phi, P, zeta) arrays for leg j.  Returns K3 with the Bardeen-chart leg identities."""
    kx, ky = [v[0] for v in kv], [v[1] for v in kv]
    Zs = [s[2] for s in sols]
    Ns = [k * k * s[0] / (a * a * Hd) for k, s in zip(ks, sols)]
    Ds = [H * n for n in Ns]
    Ps = [s[1] for s in sols]
    return K3f(a, H, Hd, *kx, *ky, *Zs, *Ds, *Ns, *Ps)


# =============================================================================== real-axis segment
def segment(bg, K3f, kv, ks, w0, w1, b0, Y, region, hfac, diag):
    e = bg.edges(w0, w1, hfac, region)
    half, mid = 0.5 * np.diff(e), 0.5 * (e[1:] + e[:-1])
    nodes = (mid[:, None] + half[:, None] * _GLX[None, :]).ravel()
    wts = (half[:, None] * _GLW[None, :]).ravel()
    kvec = np.repeat(ks, 2)
    y0 = np.concatenate([b0] + [Y[j][s] for j in range(3) for s in range(2)]).astype(float)
    sol = solve_ivp(make_rhs(bg, kvec, region), (w0, w1), y0, t_eval=np.concatenate([nodes, [w1]]),
                    rtol=RTOL, atol=_atol(y0, bg.nb), method="DOP853")
    assert sol.success, sol.message
    nb = bg.nb
    bn = sol.y[:nb, :-1]
    m = sol.y[nb:, :-1].reshape(6, 3, -1)
    a, H, Hd, J = bg.funcs(nodes, bn, region)
    R = np.zeros(8)
    for ic, c in enumerate(COMBOS):
        sols = [m[2 * j + c[j]] for j in range(3)]
        R[ic] = float(np.sum(wts * J * kernel_on(K3f, kv, ks, a, H, Hd, sols)))
    # gates: Wronskian 2 a k (P1 Phi2 - P2 Phi1) = 1 ; zeta = Phi - H P on the constant-zeta branch
    for j in range(3):
        W = 2 * a * ks[j] * (m[2 * j][1] * m[2 * j + 1][0] - m[2 * j + 1][1] * m[2 * j][0])
        diag["wronskian_dev"] = max(diag.get("wronskian_dev", 0.0), float(np.max(np.abs(W - 1))))
        zr = m[2 * j][0] - H * m[2 * j][1]
        diag["zeta_identity_dev"] = max(diag.get("zeta_identity_dev", 0.0),
                                        float(np.max(np.abs(zr - m[2 * j][2]) / (np.abs(m[2 * j][2]) + 1e-300))))
    yf = sol.y[:, -1]
    Yn = [[yf[nb + 3 * (2 * j + s): nb + 3 * (2 * j + s) + 3].copy() for s in range(2)] for j in range(3)]
    return R, yf[:nb].copy(), Yn


# =============================================================================== crossing
def A_fp(m, n, R):
    """Antiderivative of ln^m(v) v^n at v = R (finite part at the lower limit)."""
    L = np.log(R)
    if n == -1:
        return L ** (m + 1) / (m + 1)
    s = 0.0
    for j in range(m + 1):
        s += (-1) ** j * factorial(m) / factorial(m - j) * L ** (m - j) / (n + 1.0) ** (j + 1)
    return R ** (n + 1.0) * s


def crossing(bg, K3f, kv, ks, wc, r, b0, Y, region, nu, diag, M=512, Nmax=90):
    nb = bg.nb
    th = np.pi + 2 * np.pi * np.arange(M + 1) / M
    kvec = np.repeat(ks, 3)
    y0 = np.concatenate([np.asarray(b0, dtype=complex)] + [np.eye(3, dtype=complex).ravel()] * 3)
    at = np.concatenate([np.full(nb, 1e-14), np.full(27, 1e-14)])
    sol = solve_ivp(make_rhs(bg, kvec, region, path=(wc, r)), (th[0], th[-1]), y0, t_eval=th,
                    rtol=RTOL, atol=at, method="DOP853")
    assert sol.success, sol.message
    bth = sol.y[:nb]
    # U[j][:, :, i]: fundamental matrix for wavenumber j at angle i (columns = unit initial vectors)
    U = [np.transpose(sol.y[nb + 9 * j: nb + 9 * j + 9].reshape(3, 3, -1), (1, 0, 2)) for j in range(3)]
    lnr, Ln = np.log(r), np.log(r) + 1j * (th - np.pi)
    F, G = [[None, None] for _ in range(3)], [[None, None] for _ in range(3)]
    Yn = [[None, None] for _ in range(3)]
    ih = M // 2
    for j in range(3):
        for s in range(2):
            v0 = np.asarray(Y[j][s], dtype=float)
            yth = np.einsum("abi,b->ai", U[j], v0)
            G0c = (yth[:, -1] - v0) / (2j * np.pi)
            diag["G_imag_rel"] = max(diag.get("G_imag_rel", 0.0), float(np.max(np.abs(G0c.imag)) / (np.max(np.abs(G0c.real)) + 1e-300)))
            Gth = np.einsum("abi,b->ai", U[j], G0c.real)
            Fth = yth - Gth * Ln[None, :]
            diag["F_single_valued_rel"] = max(diag.get("F_single_valued_rel", 0.0),
                                              float(np.max(np.abs(Fth[:, -1] - Fth[:, 0]) / (np.abs(Fth[:, 0]) + 1e-300))))
            out = Fth[:, ih] + Gth[:, ih] * (lnr + nu)
            diag["PV_imag_rel"] = max(diag.get("PV_imag_rel", 0.0), float(np.max(np.abs(out.imag) / (np.abs(out.real) + 1e-300))))
            F[j][s], G[j][s], Yn[j][s] = Fth[:, :M], Gth[:, :M], out.real.copy()
    w = wc + r * np.exp(1j * th[:M])
    a, H, Hd, J = bg.funcs(w, bth[:, :M], region)
    uc = r * np.exp(1j * th[:M])
    ns = np.arange(-3, Nmax + 1)
    E = np.exp(-1j * np.outer(ns, th[:M])) / (r ** ns)[:, None] / M           # c_n = sum_i f_i E[n, i]
    wl = np.array([[(-1.0) ** n * A_fp(m, n, r) + np.exp(-nu * (n + 1.0)) * A_fp(m, n, r * np.exp(nu)) for n in ns] for m in range(4)])
    inner = np.zeros(8)
    # analytic prediction of the double pole: 6 J prod(k^2 Phi_c)/(a^3 h^2), h = dHdot/dw at the crossing
    hw = np.mean(Hd / uc).real
    ac, Jc = np.mean(a).real, np.mean(J).real
    for ic, c in enumerate(COMBOS):
        Kv = np.empty((4, M), dtype=complex)
        for il, ell in enumerate(LNODES):
            sols = [F[j][c[j]] + ell * G[j][c[j]] for j in range(3)]
            Kv[il] = J * kernel_on(K3f, kv, ks, a, H, Hd, sols)
        Gm = VINV @ Kv                                                         # (4, M): coefficient of ln^m
        C = (Gm @ E.T)                                                         # (4, len(ns))
        scale = np.max(np.abs(C.real) * r ** ns[None, :]) + 1e-300
        diag["laurent_imag_rel"] = max(diag.get("laurent_imag_rel", 0.0), float(np.max(np.abs(C.imag) * r ** ns[None, :]) / scale))
        diag["laurent_tail_rel"] = max(diag.get("laurent_tail_rel", 0.0), float(np.max(np.abs(C.real[:, -4:]) * r ** ns[None, -4:]) / scale))
        diag["cubic_pole_rel"] = max(diag.get("cubic_pole_rel", 0.0), float(np.max(np.abs(C.real[:, 0])) * r ** -3 / scale))
        inner[ic] = float(np.sum(C.real * wl))
        if c == (1, 1, 1):
            d2 = C.real[0, 1]
            pred = 6 * Jc * np.prod([ks[j] ** 2 * np.mean(F[j][1][0]).real for j in range(3)]) / (ac**3 * hw**2)
            diag["double_pole_vs_analytic_rel"] = max(diag.get("double_pole_vs_analytic_rel", 0.0), float(abs(d2 / pred - 1)))
            diag["double_pole_log_rel"] = max(diag.get("double_pole_log_rel", 0.0), float(np.max(np.abs(C.real[1:, 1])) / abs(d2)))
            diag.setdefault("pole_table", []).append(dict(
                crossing_at=float(wc), double_pole_ln0=float(d2), double_pole_analytic=float(pred),
                simple_pole_ln0123=[float(x) for x in C.real[:, 2]], cubic_pole_ln0123=[float(x) for x in C.real[:, 0]],
                fp_divergence_coefficient_of_1_over_delta=float(2 * d2)))
    return inner, bth[:, ih].real.copy(), Yn


# =============================================================================== driver
def coef(c, ks):
    """u*_j = (b1 + i b2)/sqrt(2 k_j): coefficient of the real-basis combination c."""
    z = 1.0 + 0j
    for j in range(3):
        z *= (1j if c[j] else 1.0) / np.sqrt(2 * ks[j])
    return z


def fnl_of(I, ustar):
    pref = ustar[0] * ustar[1] * ustar[2]
    Pw = [abs(u) ** 2 for u in ustar]
    return float(5.0 / 6.0 * (-2.0 * np.imag(pref * I)) / (Pw[0] * Pw[1] + Pw[0] * Pw[2] + Pw[1] * Pw[2]))


def run(bg, K3f, kt=1e-3, fac=50.0, nu=0.0, hfac=1.0, r_fac=1.0, delta=0.15, npts_c=120001, Ic=None, nu_a=0.0):
    """f_NL^after, end to end.  nu is row 9b's extension parameter: the finite part of the log branch is
    shifted by nu' = -nu at the first crossing and nu' = +nu at the second (nu = 0: principal value); this
    is the assignment that maps into itself under t -> -t.  nu_a adds the SAME shift at both crossings
    (nu'_1 = -nu + nu_a, nu'_2 = nu + nu_a), which is the time-asymmetric direction of the two-parameter
    freedom (one parameter per crossing)."""
    k = kt / bg.eta_B
    kv = L9.triangle(SQUEEZE * k, k)
    ks = [float(np.hypot(*v)) for v in kv]
    if Ic is None:
        Ic = contour_integral(bg, K3f, kv, ks, delta, npts_c)
    Y = [dust_ic(bg, kk) for kk in ks]
    u_match = [(Y[j][0][2] - 1j * Y[j][1][2]) / np.sqrt(2 * ks[j]) for j in range(3)]
    f_before = fnl_of(Ic, u_match)
    R, diag, parts = np.zeros(8), {}, []
    b, w, ncross = bg.b_match.copy(), bg.w_match, 0
    cf = np.array([coef(c, ks) for c in COMBOS])
    for step in bg.plan(fac, r_fac):
        if step[0] == "seg":
            dR, b, Y = segment(bg, K3f, kv, ks, w, step[1], b, Y, step[2], hfac, diag)
            w = step[1]
            parts.append(("seg_to_%.6g" % w, dR))
        else:
            nup = (-nu if ncross == 0 else nu) + nu_a
            dR, b, Y = crossing(bg, K3f, kv, ks, step[1], step[2], b, Y, None, nup, diag)
            w, ncross = step[1] + step[2], ncross + 1
            parts.append(("fp_crossing_%d" % ncross, dR))
        R += dR
    ustar = [(Y[j][0][2] - 1j * Y[j][1][2]) / np.sqrt(2 * ks[j]) for j in range(3)]
    I = Ic + np.sum(cf * R)
    out = dict(background=bg.name, k_etaB=kt, eta_star_over_etaB=fac, k_eta_star=kt * fac, nu=nu, nu_a=nu_a, hfac=hfac, r_fac=r_fac,
               f_NL_after=fnl_of(I, ustar), f_NL_before_dust=f_before,
               parts=dict(contraction=fnl_of(Ic, ustar), **{n: fnl_of(np.sum(cf * dR), ustar) for n, dR in parts}),
               zeta_growing_star=float(Y[1][1][2]), zeta_growing_match=float(dust_ic(bg, ks[1])[1][2]),
               diag=diag)
    return out, Ic


def s1_growing(bg, kt, fac):
    """Scheme S1 (z = a) growing-branch zeta at t*, same dust data: zetaddot + 3H zetadot + k^2 zeta/a^2 = 0."""
    k = kt / bg.eta_B
    y = dust_ic(bg, k)[1]
    a, H, Hd, J = [float(np.real(v)) for v in bg.funcs(bg.w_match, bg.b_match, bg.match_region)]
    zd = k * k * H * y[0] / (a * a * Hd)
    st = np.concatenate([bg.b_match, [y[2], zd]])
    w, nb = bg.w_match, bg.nb

    def rhs(s, v, region):
        a, H, Hd, J = bg.funcs(s, v[:nb], region)
        o = np.empty_like(v)
        if nb:
            o[:nb] = J * np.asarray(bg.brhs(s, v[:nb], region))
        o[nb], o[nb + 1] = J * v[nb + 1], J * (-3 * H * v[nb + 1] - k * k * v[nb] / (a * a))
        return o
    stops = [(s[1], s[2]) for s in bg.plan(fac) if s[0] == "seg"]
    stops = [stops[-1]] if bg.name != "quintin" else stops
    for w1, region in stops:
        sol = solve_ivp(rhs, (w, w1), st, args=(region,), rtol=1e-12, atol=1e-14 * abs(y[2]), method="DOP853")
        st, w = sol.y[:, -1], w1
    return float(st[nb])
