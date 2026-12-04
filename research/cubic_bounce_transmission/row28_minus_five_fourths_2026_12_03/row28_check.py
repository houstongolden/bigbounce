#!/usr/bin/env python3
"""Row 28: numerical check of the analytic derivation of f_NL^after = -5/4 (see the .md in this directory).

Reuses, unmodified, the row-24 engine (`../row24_cubic_smooth_crossing_2026_11_30/row24_engine.py`) and the
committed 184-term raw ADM cubic kernel.  Nothing here is tuned to a target.

The derivation has four steps, each of which is a statement about the eight real-basis trilinear integrals
R[s1, s2, s3] = FP int_{-T}^{T} K3(b_s1, b_s2, b_s3) dt that the engine already computes.  This script takes
the integration window symmetric, [-T, T], changes each leg's real basis (b1, b2) to the time-reversal
eigenbasis (e = even, o = odd; e(T) = o(T) = 1), and tests:

  S1  selection rule     R(p1, p2, p3) = 0 when the number of odd legs is odd          [time-reversal]
  S2  exchange           R(o; o, e) = R(o; e, o) on the isoceles triangle                [k2 = k3]
  S3  dilation identity  R(e; o, o) = 3 W [o(T) - o(-T)] = 6 W,  R(e; e, e) = R(e; e, o) = 0   [zeta -> zeta + c]
  S4  assembly           f = (5/6) zeta2_S / (zeta_L zeta_S),
                         zeta2_S = (1/W) [ o(T) R(G; e, G) - e(T) R(G; o, G) ],  G = growing mode
                         -> -(5/6) * 6 * (A_e^L / G_L) (A_o^S / G_S) -> -(5/6)(6)(1/2)(1/2) = -5/4

and then three predictions the derivation makes that row 24 did not test:

  P1  the limit is exactly -5/4: squeezing and k eta_B scans, extrapolated;
  P2  a time-asymmetric continuation violates S1 (and only S1);
  P3  falsifier: a time-symmetric bounce whose asymptotic phases are NOT dust (a = (1 + eta^2)^{3/2},
      eps_late = 4/3, growing mode eta^-5) must also give -5/4.

Run:  /usr/bin/python3 row28_check.py      (numpy 1.26, scipy 1.13, sympy 1.14; local CPU, about 2 min)
"""
import json, os, sys, time
import numpy as np
import sympy as sp
from scipy.integrate import simpson
from scipy.special import spherical_jn, spherical_yn

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "row24_cubic_smooth_crossing_2026_11_30"))
import row24_engine as E  # noqa: E402

L9 = E.L9
LOG = []
PE, PO = 0, 1                                   # index of the even / odd solution in the (e, o) basis


def log(s=""):
    print(s, flush=True)
    LOG.append(s)


# ============================================================================ step 0: the algebra, in sympy
def algebra_gate():
    """The abstract version of the argument (Sec. 5 of the .md): a bilinear transfer map in the squeezed sector,
    constrained by (i) dilation, (ii) time reversal S M S M = 1, (iii) symplecticity with omega = e^{3 c_L} dc ^ dd.
    Solves for the coefficient a_dd of d_L d_S in c'_S and returns (6/5) f_NL = a_dd / alpha^2."""
    al = sp.symbols("alpha", nonzero=True)
    names = ["a_cc", "a_cd", "a_dc", "a_dd", "b_cc", "b_cd", "b_dc", "b_dd"]
    a_cc, a_cd, a_dc, a_dd, b_cc, b_cd, b_dc, b_dd = co = sp.symbols(names)
    cL, dL, cS, dS, eps = sp.symbols("c_L d_L c_S d_S epsilon")

    def M(cL, dL, cS, dS):
        return (cL + al * dL, dL,
                cS + al * dS + eps * (a_cc * cL * cS + a_cd * cL * dS + a_dc * dL * cS + a_dd * dL * dS),
                dS + eps * (b_cc * cL * cS + b_cd * cL * dS + b_dc * dL * cS + b_dd * dL * dS))

    def S(cL, dL, cS, dS):
        return (cL, -dL, cS, -dS)

    out = S(*M(*S(*M(cL, dL, cS, dS))))
    eqs = []
    for expr, ref in zip(out[2:], (cS, dS)):
        lin = sp.expand(sp.series(sp.expand(expr - ref), eps, 0, 2).removeO())
        eqs += [c for c in sp.Poly(lin, cL, dL, cS, dS, eps).coeffs()]
    dilation = {a_cc: 0, a_cd: 0, b_cc: 0, b_cd: 0}
    eqs_T = [sp.simplify(e.subs(dilation)) for e in eqs]
    # symplectic: e^{3 c'_L} det d(c'_S, d'_S)/d(c_S, d_S) = e^{3 c_L}, to first order in the long mode
    cp, dp = M(cL, dL, cS, dS)[2:]
    det = sp.Matrix([[sp.diff(cp, cS), sp.diff(cp, dS)], [sp.diff(dp, cS), sp.diff(dp, dS)]]).det()
    symp = sp.expand(sp.series(sp.expand((1 + 3 * eps * (cL + al * dL)) * det - (1 + 3 * eps * cL)), eps, 0, 2).removeO())
    eqs_S = [sp.simplify(c.subs(dilation)) for c in sp.Poly(symp, cL, dL, cS, dS, eps).coeffs()]
    sol = sp.solve([e for e in eqs_T + eqs_S if e != 0], [a_dd, b_dc, a_dc], dict=True)[0]
    six_fifths_f = sp.simplify(sol[a_dd] / al**2)
    f = sp.Rational(5, 6) * six_fifths_f
    # same algebra in d spatial dimensions (sqrt(h) = a^d e^{d zeta}): replace the 3 by d
    return dict(a_dd=str(sol[a_dd]), b_dc=str(sol[b_dc]), a_dc_plus_b_dd=str(sp.simplify(sol[a_dc] + b_dd)),
                six_fifths_fNL=str(six_fifths_f), f_NL=str(f), passed=bool(f == sp.Rational(-5, 4)))


# ============================================================================ backgrounds added here
class QuintinWindow(E.SharpQuintin):
    """The committed sharp Quintin-type background, with the dust match point moved back to -t* so that the
    engine's integration window is [-t*, t*].  The dust branch is exact for |t| > tm, so nothing is approximated."""
    def __init__(self, fac):
        super().__init__()
        self.fac = fac
        ws = self.w_star(fac)
        self.w_match, self.match_region = -ws, "c"
        self.em0 = float(self.q.eta_m(-ws))

    def plan(self, fac, r_fac=1.0):
        return [("seg", -self.tm, "c"), ("seg", self.tm, "w"), ("seg", self.w_star(fac), "e")]


class PolyQ(E.Poly):
    """a = (1 + eta^2)^{q/2}.  q = 2 is the committed poly background.  Asymptotically a -> |eta|^q, a constant
    eps = 1 + 1/q phase; H = q eta (1+eta^2)^{-q/2-1}, Hdot = q (1 - (q+1) eta^2)(1 + eta^2)^{-q-2}, with simple
    zeros of Hdot at eta = +-1/sqrt(q+1) = +-eta_B.  Time-symmetric."""
    def __init__(self, q, match_fac=400.0):
        self.q, self.kappa, self.A = float(q), 0.0, 1.0
        self.eta_B = 1.0 / np.sqrt(q + 1.0)
        self.name = "polyq%g" % q
        self.wc = [-self.eta_B, self.eta_B]
        eta_m = -match_fac * self.eta_B
        self.w_match = eta_m
        self.em0 = -float(np.sqrt(1 + eta_m**2))
        self.b_match, self.match_region = np.zeros(0), None

    def funcs(self, w, b, region):
        q, g = self.q, 1 + w * w
        a = g ** (q / 2)
        return a, q * w * g ** (-q / 2 - 1), q * (1 - (q + 1) * w * w) * g ** (-q - 2), a

    def w_star(self, fac):
        return fac * self.eta_B

    def plan(self, fac, r_fac=1.0):
        r = 0.35 * self.eta_B * r_fac
        return [("seg", self.wc[0] - r, None), ("cross", self.wc[0], r), ("seg", self.wc[1] - r, None),
                ("cross", self.wc[1], r), ("seg", self.w_star(fac), None)]


# ---------------------------------------------------------------------------- power-law (constant-eps) vacuum
def pl_real_basis(l, x):
    """Real solutions of v'' + (k^2 - l(l+1)/eta^2) v = 0, x = k eta < 0 or > 0; u = (g1 - i g2)/sqrt(2k) is the
    adiabatic vacuum up to a constant phase.  g1 is the constant-zeta branch, g2 the growing one.
    l = 1 (dust, q = 2): the committed L9.matter_real_basis.  l = 2 (q = 3): g1 = -x j_2(x), g2 = -x y_2(x)."""
    x = np.asarray(x, dtype=float)
    if l == 1:
        g1, g2, d1, d2 = L9.matter_real_basis(1.0, x)
        return g1, g2, d1, d2
    assert l == 2
    ax, sg = np.abs(x), np.sign(x)
    j, dj = spherical_jn(2, ax), spherical_jn(2, ax, derivative=True)
    y, dy = spherical_yn(2, ax), spherical_yn(2, ax, derivative=True)
    # S_2 = x j_2 is odd in x, C_2 = -x y_2 is even;  g1 = -S_2 (constant branch), g2 = C_2 (growing branch)
    return -sg * ax * j, -ax * y, -(j + ax * dj), -sg * (y + ax * dy)


def pl_conj_mode(l, k, em):
    """Analytic continuation of u* to complex eta (the leg that the in-in contour needs), and d/d eta."""
    x = k * em
    if l == 1:
        return L9.matter_mode(k, em, 0.0, 1.0)
    f = -1j * np.exp(1j * x) * (1 + 3j / x - 3 / x**2)
    df = -1j * np.exp(1j * x) * (1j - 3 / x - 6j / x**2 + 6 / x**3)
    return f / np.sqrt(2 * k), k * df / np.sqrt(2 * k)


def pl_ic(bg, k, q):
    """Same construction as E.dust_ic, for a = A|eta|^q (z = sqrt(2 eps) a, eps = 1 + 1/q)."""
    l, em = int(round(q)) - 1, bg.em0
    eps = 1.0 + 1.0 / q
    g1, g2, d1, d2 = pl_real_basis(l, np.array([k * em]))
    a_d = bg.A * (-em) ** q
    z, dz = np.sqrt(2 * eps) * a_d, -np.sqrt(2 * eps) * bg.A * q * (-em) ** (q - 1)
    a, H, Hd, J = [float(np.real(v)) for v in bg.funcs(bg.w_match, bg.b_match, bg.match_region)]
    out = []
    for g, dg in ((g1[0], k * d1[0]), (g2[0], k * d2[0])):
        zeta = g / z
        zdot = (dg * z - g * dz) / z**2 / a_d
        Phi = a * a * Hd * zdot / (k * k * H)
        out.append(np.array([Phi, (Phi - zeta) / H, zeta]))
    return out


def pl_contour(bg, K3f, kv, ks, q, delta=0.15, npts=120001):
    """Same contour as E.contour_integral, for a = A|eta|^q."""
    l, em0, eps = int(round(q)) - 1, bg.em0, 1.0 + 1.0 / q
    Lc = 70.0 / (sum(ks) * delta)
    s = -np.concatenate([[0.0], np.geomspace(1e-6 * abs(em0), Lc, npts - 1)])[::-1]
    em = em0 + s * (1 - 1j * delta)
    a = bg.A * (-em) ** q
    H = -q / (bg.A * (-em) ** (q + 1))
    Hd = -eps * H**2
    z, dz = np.sqrt(2 * eps) * a, -np.sqrt(2 * eps) * bg.A * q * (-em) ** (q - 1)
    ZD = []
    for kk in ks:
        vb, dvb = pl_conj_mode(l, kk, em)
        ZD.append((vb / z, (dvb * z - vb * dz) / z**2 / a))
    legs = L9.onshell_legs(ZD, kv, a, H, Hd, eps)
    Kc = L9.kernel_values(K3f, kv, a, H, Hd, legs) * a * (1 - 1j * delta)
    return simpson(np.real(Kc), x=s) + 1j * simpson(np.imag(Kc), x=s)


# ============================================================================ the symmetric-window driver
FLIP = np.array([1.0, -1.0, 1.0])               # (Phi, P, zeta) under t -> -t


def general_triangle(kL, kS, mu):
    """Squeezed triangle with (k3 - k2)/k1 = mu.  mu = 0 is the committed isoceles triangle."""
    k2, k3 = kS - 0.5 * mu * kL, kS + 0.5 * mu * kL
    x2 = (k3**2 - k2**2 - kL**2) / (2 * kL)
    return [(kL, 0.0), (x2, np.sqrt(k2**2 - x2**2)), (-kL - x2, -np.sqrt(k2**2 - x2**2))]


def drive(bg, K3f, kt, fac, nu=0.0, nu_a=0.0, squeeze=0.02, mu=0.0, q=2.0, hfac=1.0):
    """E.run with the integral split at -w* (so that the last piece is the symmetric window [-w*, w*]), returning
    the eight real-basis integrals of each piece and the basis states at -w* and +w*."""
    k = kt / bg.eta_B
    kv = L9.triangle(squeeze * k, k) if mu == 0.0 else general_triangle(squeeze * k, k, mu)
    ks = [float(np.hypot(*v)) for v in kv]
    if q == 2.0:
        Ic = E.contour_integral(bg, K3f, kv, ks)
        Y = [E.dust_ic(bg, kk) for kk in ks]
    else:
        Ic = pl_contour(bg, K3f, kv, ks, q)
        Y = [pl_ic(bg, kk, q) for kk in ks]
    diag, b, w = {}, bg.b_match.copy(), bg.w_match
    ws = bg.w_star(fac)
    steps = bg.plan(fac)
    R_pre = np.zeros(8)
    if w < -ws - 1e-12:
        R_pre, b, Y = E.segment(bg, K3f, kv, ks, w, -ws, b, Y, steps[0][2], hfac, diag)
        w = -ws
    Ym = [[y.copy() for y in Yj] for Yj in Y]
    R_win, ncross = np.zeros(8), 0
    for step in steps:
        if step[0] == "seg":
            dR, b, Y = E.segment(bg, K3f, kv, ks, w, step[1], b, Y, step[2], hfac, diag)
            w = step[1]
        else:
            nup = (-nu if ncross == 0 else nu) + nu_a
            dR, b, Y = E.crossing(bg, K3f, kv, ks, step[1], step[2], b, Y, None, nup, diag)
            w, ncross = step[1] + step[2], ncross + 1
        R_win += dR
    cf = np.array([E.coef(c, ks) for c in E.COMBOS])
    aT, HT = [float(np.real(v)) for v in bg.funcs(ws, b, steps[-1][2])[:2]]
    ustar = [(Y[j][0][2] - 1j * Y[j][1][2]) / np.sqrt(2 * ks[j]) for j in range(3)]
    f_tot = E.fnl_of(Ic + np.sum(cf * (R_pre + R_win)), ustar)
    return dict(ks=ks, Ic=Ic, R_pre=R_pre, R_win=R_win, Ym=Ym, Yp=Y, cf=cf, ustar=ustar, f_total=f_tot,
                f_contraction=E.fnl_of(Ic, ustar), f_pre=E.fnl_of(np.sum(cf * R_pre), ustar),
                f_window=E.fnl_of(np.sum(cf * R_win), ustar), wronskian_dev=diag.get("wronskian_dev"), a3H_T=aT**3 * HT)


def background_I(bg, wmax=1e7):
    """I = int dt/a^3 / PV int dt/(a^3 eps): the P-SU growth-weighted mean (1/zeta_f) int eps zetadot dt of the
    k -> 0 growing mode over the whole history (principal-value member), from the background alone."""
    from scipy.integrate import quad
    z0 = np.zeros(0)

    def f1(w):
        a, H, Hd, J = bg.funcs(w, z0, None)
        return J / a**3

    def f2(w):
        a, H, Hd, J = bg.funcs(w, z0, None)
        return -J * H * H / (Hd * a**3)
    wc = bg.wc[1]
    def tail(f):                                              # the integrand is concentrated at w = O(1): split the tail
        cuts = [2 * wc, 10 * wc, 100 * wc, 1e4 * wc, wmax]
        return sum(quad(f, cuts[i], cuts[i + 1], epsabs=1e-14, epsrel=1e-12, limit=400)[0] for i in range(4))
    num = 2 * (quad(f1, 0, 2 * wc, epsabs=1e-13, epsrel=1e-13)[0] + tail(f1))
    den = 2 * (quad(lambda w: f2(w) * (w - wc), 0, 2 * wc, weight="cauchy", wvar=wc, epsabs=1e-13, epsrel=1e-13)[0] + tail(f2))
    return float(num / den)


def window_analysis(d):
    """Change each leg to the time-reversal eigenbasis and evaluate S1-S4 on the window integrals."""
    ks, Ym, Yp, Rw = d["ks"], d["Ym"], d["Yp"], d["R_win"].reshape(2, 2, 2)
    X, W, tau_res, tau_sq = [], [], 0.0, 0.0
    wr = lambda x, y: x[1] * y[0] - y[1] * x[0]               # symplectic product, (Phi, P) components
    for j in range(3):
        b1, b2 = Ym[j]
        w12 = wr(b1, b2)
        tau = np.zeros((2, 2))
        for s in range(2):
            rev = FLIP * Yp[j][s]                             # state of (T b_s) at -T
            tau[s] = [wr(rev, b2) / w12, wr(b1, rev) / w12]   # exact projection on (b1, b2)
            fit = tau[s, 0] * b1 + tau[s, 1] * b2
            tau_res = max(tau_res, float(abs(fit[2] - rev[2]) / (abs(tau[s, 0] * b1[2]) + abs(tau[s, 1] * b2[2]))))
        tt = tau @ tau - np.eye(2)                             # must vanish; compare entrywise to |tau||tau|
        tau_sq = max(tau_sq, float(np.max(np.abs(tt) / (np.abs(tau) @ np.abs(tau)))))
        xe = 0.5 * (np.array([1.0, 0.0]) + tau[0])             # e = (b1 + T b1)/2
        xo = 0.5 * (np.array([0.0, 1.0]) - tau[1])             # o = (b2 - T b2)/2
        zT = np.array([Yp[j][0][2], Yp[j][1][2]])              # zeta of b1, b2 at +T
        xe, xo = xe / (xe @ zT), xo / (xo @ zT)                # e(T) = o(T) = 1
        Xj = np.array([xe, xo])
        X.append(Xj)
        W.append(ks[j] * np.linalg.det(Xj))                    # W_eo = W_12 det X,  W_12 = k
    Reo = np.einsum("ai,bj,ck,ijk->abc", X[0], X[1], X[2], Rw)  # raw R in the (e, o) basis, legs (L, S, S')
    Ws = W[1]
    # the raw Lagrangian contains the total derivative d/dt(-2 a^3 H e^{3 zeta}); its cubic part is
    # F3 = -54 a^3 H x1 x2 x3.  With e(+-T) = 1, o(+-T) = +-1 and a^3 H odd, [F3]_{-T}^{T} = -54 a^3H(T) [1 + (-1)^{n_o}].
    a3H = d["a3H_T"]
    bnd = np.zeros((2, 2, 2))
    for p in np.ndindex(2, 2, 2):
        bnd[p] = -54.0 * a3H * (1 + (-1) ** sum(p))
    r_raw = Reo / Ws
    r = (Reo - bnd) / Ws                                      # bulk integrals, in units of W_S
    odd = [r[PO, PE, PE], r[PE, PO, PE], r[PE, PE, PO], r[PO, PO, PO]]
    # growing mode G_j = b2_j = A_e e + A_o o
    Ainv = [np.linalg.inv(Xj) for Xj in X]                     # rows: b1, b2 in terms of (e, o)
    Ae, Ao = [Ainv[j][1, PE] for j in range(3)], [Ainv[j][1, PO] for j in range(3)]
    G = [Ae[j] + Ao[j] for j in range(3)]                      # G_j(T)
    wL, wS3 = (Ae[0] / G[0], Ao[0] / G[0]), (Ae[2] / G[2], Ao[2] / G[2])
    # zeta2_S(T)/(G_L G_S), output leg 2, source legs L (1) and S' (3):  (1/W)[o(T) R(G; e, G) - e(T) R(G; o, G)]
    t_dil = -wL[0] * wS3[1] * r[PE, PO, PO]
    t_N = wL[1] * (wS3[1] * r[PO, PE, PO] - wS3[0] * r[PO, PO, PE])
    t_eee = wL[0] * wS3[0] * r[PE, PE, PE]
    t_odd = (wL[1] * wS3[0] * r[PO, PE, PE] + wL[0] * wS3[1] * r[PE, PE, PO]
             - wL[0] * wS3[0] * r[PE, PO, PE] - wL[1] * wS3[1] * r[PO, PO, PO])
    # the same classical expression with the RAW integrals must equal the engine's in-in number for the window
    rr = r_raw
    raw_cl = (wL[1] * wS3[0] * rr[PO, PE, PE] + wL[0] * wS3[1] * rr[PE, PE, PO] + wL[1] * wS3[1] * rr[PO, PE, PO] + wL[0] * wS3[0] * rr[PE, PE, PE]
              - wL[1] * wS3[0] * rr[PO, PO, PE] - wL[0] * wS3[1] * rr[PE, PO, PO] - wL[0] * wS3[0] * rr[PE, PO, PE] - wL[1] * wS3[1] * rr[PO, PO, PO])
    return dict(
        T_reversal_zeta_residual=tau_res, tau_squared_minus_1=tau_sq,
        boundary_term_over_W=float(-108.0 * a3H / Ws),
        S1_odd_over_6W=[float(x / 6.0) for x in odd],
        S2_R_ooe=float(r[PO, PO, PE]), S2_R_oeo=float(r[PO, PE, PO]),
        S2_exchange_abs=float(abs(r[PO, PO, PE] - r[PO, PE, PO])),
        S3_R_eoo_over_6W=float(r[PE, PO, PO] / 6.0), S3_R_eee_over_6W=float(r[PE, PE, PE] / 6.0),
        even_fraction_L=float(wL[0]), odd_fraction_S=float(wS3[1]),
        S4_terms=dict(dilation=float(5 / 6 * t_dil), exchange_remainder=float(5 / 6 * t_N),
                      eee=float(5 / 6 * t_eee), T_odd=float(5 / 6 * t_odd)),
        S4_f_window_bulk=float(5 / 6 * (t_dil + t_N + t_eee + t_odd)),
        S4_f_window_predicted=float(-5.0 * wL[0] * wS3[1]),
        classical_raw_window=float(5 / 6 * raw_cl))


def report(tag, d, wa):
    log("   %-30s f_total %+.6f   [raw pieces: contraction %+.5f, pre-window %+.5f, window %+.6f]" %
        (tag, d["f_total"], d["f_contraction"], d["f_pre"], d["f_window"]))
    log("      linear T-reversal: zeta residual %.1e, tau^2 - 1 = %.1e ;  classical response with raw integrals %+.6f (engine window %+.6f)" %
        (wa["T_reversal_zeta_residual"], wa["tau_squared_minus_1"], wa["classical_raw_window"], d["f_window"]))
    # The window holds the total derivative d/dt(-2 a^3 H e^{3 zeta}); its cubic part is removed analytically, so a
    # numerical time-reversal residual r of the propagated linear modes leaks into the odd integrals as r x boundary/6W.
    leak = wa["T_reversal_zeta_residual"] * abs(wa["boundary_term_over_W"]) / 6
    ok = leak < 2e-3 and abs(wa["classical_raw_window"] - d["f_window"]) < 2e-3
    wa["decomposition_well_conditioned"], wa["boundary_leak_estimate"] = bool(ok), float(leak)
    log("      window decomposition %s  [numerical leak estimate residual x boundary/6W = %.1e]" % ("WELL-CONDITIONED" if ok else
        "ILL-CONDITIONED (S1-S4 lines below are limited by the linear-solver precision, not evidence either way; f_total is unaffected)", leak))
    log("      S1 odd bulk integrals /6W:  (o;e,e) %+.1e  (e;o,e) %+.1e  (e;e,o) %+.1e  (o;o,o) %+.1e     [boundary term/W = %.1f]" %
        (tuple(wa["S1_odd_over_6W"]) + (wa["boundary_term_over_W"],)))
    log("      S2 R(o;o,e)/W %+.6f   R(o;e,o)/W %+.6f   |diff| %.1e" % (wa["S2_R_ooe"], wa["S2_R_oeo"], wa["S2_exchange_abs"]))
    log("      S3 R(e;o,o)/6W %.6f   R(e;e,e)/6W %+.1e" % (wa["S3_R_eoo_over_6W"], wa["S3_R_eee_over_6W"]))
    t = wa["S4_terms"]
    log("      S4 bulk window: dilation %+.6f  exchange remainder %+.1e  eee %+.1e  T-odd %+.1e ;  sum %+.6f ;  f_total - sum = %+.1e" %
        (t["dilation"], t["exchange_remainder"], t["eee"], t["T_odd"], wa["S4_f_window_bulk"], d["f_total"] - wa["S4_f_window_bulk"]))
    log("         -5 (A_e/G)_L (A_o/G)_S = %+.6f   [even fraction of G_L %.6f, odd fraction of G_S %.6f]" %
        (wa["S4_f_window_predicted"], wa["even_fraction_L"], wa["odd_fraction_S"]))


def slim(d, wa):
    return dict(f_total=d["f_total"], f_contraction=d["f_contraction"], f_pre_window=d["f_pre"], f_window=d["f_window"],
                wronskian_dev=d["wronskian_dev"], window=wa)


def main():
    t0 = time.time()
    out = {"date": "2026-12-03", "engine": "row24_engine.py (unmodified)", "target": -1.25}
    log("=" * 100)
    log("STEP 0  algebra (sympy): dilation + time reversal + symplectic form e^{3 c_L} dc ^ dd")
    out["algebra"] = alg = algebra_gate()
    log("   a_dd = %s ;  b_dc = %s ;  a_dc + b_dd = %s ;  (6/5) f_NL = %s ;  f_NL = %s  -> %s" %
        (alg["a_dd"], alg["b_dc"], alg["a_dc_plus_b_dd"], alg["six_fifths_fNL"], alg["f_NL"], "PASS" if alg["passed"] else "FAIL"))

    K3, _ = L9.build_kernels()
    K3f = L9.kernel_fn(K3)

    # ------------------------------------------------------------------ reproduce row 24 first
    log("\n" + "=" * 100)
    log("GATE  this driver reproduces the committed row-24 numbers (k eta_B = 1e-3, eta* = 15 eta_B)")
    ref = json.load(open(os.path.join(E.HERE, "results.json")))
    gate = {}
    for name, bg, want in (("lqc", E.LQC(), ref["lqc"]["headline_PV"]["f_NL_after"]),
                           ("poly", E.Poly(), ref["poly"]["headline_PV"]["f_NL_after"]),
                           ("quintin", E.SharpQuintin(), ref["gate_A"]["f_after_eta_star_15"])):
        r, _ = E.run(bg, K3f, 1e-3, 15.0)
        d = drive(bg, K3f, 1e-3, 15.0) if name != "quintin" else None
        mine = d["f_total"] if d else r["f_NL_after"]
        gate[name] = dict(committed=want, engine_now=r["f_NL_after"], this_driver=mine, diff=mine - want)
        log("   %-8s committed %+.9f   this driver %+.9f   diff %+.1e" % (name, want, mine, mine - want))
    d2 = drive(PolyQ(2.0), K3f, 1e-3, 15.0)
    gate["polyq2_class"] = dict(this_driver=d2["f_total"], diff=d2["f_total"] - ref["poly"]["headline_PV"]["f_NL_after"])
    log("   PolyQ(q=2) class (general-q formulas) %+.9f   diff %+.1e" % (d2["f_total"], gate["polyq2_class"]["diff"]))
    gate["passed"] = bool(max(abs(v["diff"]) for v in gate.values()) < 1e-7)
    out["gate_reproduce_row24"] = gate
    log("   gate %s" % ("PASS" if gate["passed"] else "FAIL"))

    # ------------------------------------------------------------------ S1-S4 on the three backgrounds
    def lqc_for(fac):
        tstar = E.LQC().w_star(fac)
        return E.LQC(t_match=max(2000.0, 8.0 * tstar))

    log("\n" + "=" * 100)
    log("S1-S4  symmetric window [-T, T], squeeze 0.02; T = eta*/eta_B.  'bulk' = raw integral minus [-54 a^3 H x1 x2 x3]_{-T}^{T}")
    out["steps"] = {}
    for name, mk in (("lqc", lqc_for), ("poly", lambda fac: E.Poly()), ("quintin", lambda fac: QuintinWindow(fac))):
        out["steps"][name] = {}
        for kt, fac in ((1e-3, 15.0), (1e-3, 30.0), (1e-3, 60.0), (1e-4, 15.0), (1e-4, 60.0)):
            bg = mk(fac)
            d = drive(bg, K3f, kt, fac)
            wa = window_analysis(d)
            out["steps"][name]["k=%g,T=%g" % (kt, fac)] = slim(d, wa)
            report("%s k eta_B=%g T=%g" % (name, kt, fac), d, wa)

    # ------------------------------------------------------------------ the continuation family
    log("\n" + "=" * 100)
    log("CONTINUATION  time-symmetric family (nu) and time-asymmetric direction (nu_a); k eta_B = 1e-3, T = 15 eta_B")
    out["continuation"] = {}
    for name, bg in (("lqc", E.LQC()), ("poly", E.Poly())):
        rows = []
        for nu, nu_a in ((0.0, 0.0), (1.0, 0.0), (2.0, 0.0), (-1.0, 0.0), (0.0, 0.5), (0.0, -0.5), (0.0, 1.0)):
            d = drive(bg, K3f, 1e-3, 15.0, nu=nu, nu_a=nu_a)
            wa = window_analysis(d)
            growth = float(d["Yp"][1][1][2] / (E.dust_ic(bg, d["ks"][1])[1][2]))
            rows.append(dict(nu=nu, nu_a=nu_a, f_total=d["f_total"], S1_max_odd_over_6W=float(np.max(np.abs(wa["S1_odd_over_6W"]))),
                             tau_squared_minus_1=wa["tau_squared_minus_1"], S3_R_eoo_over_6W=wa["S3_R_eoo_over_6W"],
                             S2_exchange_abs=wa["S2_exchange_abs"], growing_zeta_T_over_match=growth, window=wa))
            log("   %-5s nu %+.1f nu_a %+.1f  f_total %+.6f   zeta_T/zeta_match %+.4e   max|odd|/6W %.1e   R(e;o,o)/6W %.6f   R(e;e,e)/6W %+.1e   T-odd part of f %+.6f" %
                (name, nu, nu_a, d["f_total"], growth, rows[-1]["S1_max_odd_over_6W"], wa["S3_R_eoo_over_6W"], wa["S3_R_eee_over_6W"], wa["S4_terms"]["T_odd"]))
        out["continuation"][name] = rows

    # ------------------------------------------------------------------ P1: is it exactly -5/4 ?
    log("\n" + "=" * 100)
    log("P1  the limit.  f_total + 5/4 against squeezing, k eta_B and T (principal value)")
    out["limit"] = {}
    for name, mk in (("lqc", lambda: E.LQC()), ("poly", lambda: E.Poly()), ("quintin", lambda: E.SharpQuintin())):
        rows = []
        for kt, fac, sq in ((1e-3, 15.0, 0.04), (1e-3, 15.0, 0.02), (1e-3, 15.0, 0.01), (1e-3, 15.0, 0.005),
                            (3e-4, 15.0, 0.02), (3e-4, 15.0, 0.005), (3e-4, 30.0, 0.005), (1e-4, 15.0, 0.005), (1e-4, 30.0, 0.005),
                            (1e-4, 15.0, 0.0025)):
            if name == "quintin":
                sq_old, E.SQUEEZE = E.SQUEEZE, sq
                r, _ = E.run(mk(), K3f, kt, fac)
                E.SQUEEZE = sq_old
                f = r["f_NL_after"]
            else:
                f = drive(mk(), K3f, kt, fac, squeeze=sq)["f_total"]
            rows.append(dict(k_etaB=kt, T=fac, squeeze=sq, f_total=f, dev=f + 1.25))
            log("   %-7s k eta_B %-7g T %-4g squeeze %-6g f_total %+.7f   f + 5/4 = %+.2e" % (name, kt, fac, sq, f, f + 1.25))
        out["limit"][name] = rows

    # ------------------------------------------------------------------ mu dependence (not fixed by the argument)
    log("\n" + "=" * 100)
    log("MU  non-isoceles squeezed triangles, mu = (k3 - k2)/k1.  The argument fixes mu = 0; a translation by the long mode's")
    log("    shift would give f(mu) = -5/4 + (5/4) I mu^2, I = int dt/a^3 / PV int dt/(a^3 eps) (P-SU's I, whole history).")
    log("    k eta_B = 1e-3, T = 15, squeeze 0.01")
    out["mu"] = {}
    for name, mk in (("lqc", lambda: E.LQC()), ("poly", lambda: E.Poly())):
        I_bg = background_I(mk())
        res = dict(I_background=I_bg, families=[])
        for nu in (0.0, 1.0):
            rows = []
            for mu in (0.0, 0.3, 0.6, 0.9):
                d = drive(mk(), K3f, 1e-3, 15.0, squeeze=0.01, mu=mu, nu=nu)
                rows.append(dict(mu=mu, f_total=d["f_total"], growing_zeta_T=float(d["Yp"][1][1][2])))
            c2 = float(np.polyfit([r["mu"] ** 2 for r in rows], [r["f_total"] for r in rows], 1)[0])
            quad_dev = float(max(abs(r["f_total"] - rows[0]["f_total"] - c2 * r["mu"] ** 2) for r in rows))
            res["families"].append(dict(nu=nu, rows=rows, mu2_slope=c2, slope_over_5_4=c2 / 1.25, max_dev_from_quadratic=quad_dev))
            log("   %-5s nu %.0f  " % (name, nu) + "  ".join("mu %.1f: %+.6f" % (r["mu"], r["f_total"]) for r in rows) +
                "   slope in mu^2 %+.5f = (5/4) x %.5f" % (c2, c2 / 1.25))
        f0, f1 = res["families"]
        res["I_principal_value_measured"] = f0["mu2_slope"] / 1.25
        res["slope_ratio_nu1_over_nu0"] = f1["mu2_slope"] / f0["mu2_slope"]
        res["zeta_f_ratio_nu0_over_nu1"] = f0["rows"][0]["growing_zeta_T"] / f1["rows"][0]["growing_zeta_T"]
        log("      I from the background alone: %.6f ;  slope/(5/4) at PV: %.6f ;  slope(nu=1)/slope(0) %.6f vs zeta_f(0)/zeta_f(1) %.6f" %
            (I_bg, res["I_principal_value_measured"], res["slope_ratio_nu1_over_nu0"], res["zeta_f_ratio_nu0_over_nu1"]))
        out["mu"][name] = res

    # ------------------------------------------------------------------ P3: the falsifier
    log("\n" + "=" * 100)
    log("P3  FALSIFIER  time-symmetric bounce with non-dust asymptotics: a = (1 + eta^2)^{3/2}, eps_late = 4/3, zeta ~ eta^-5")
    log("    alternatives a dust-only coincidence would allow: -5 eps/6 = -1.1111, -5 (1 - eps/3)^2 = -1.5432, (4/7) f_before")
    out["falsifier"] = {"background": "a = (1+eta^2)^(3/2)", "eps_late": 4.0 / 3.0, "rows": []}
    bgq = PolyQ(3.0)
    for kt, fac, sq in ((1e-2, 8.0, 0.05), (1e-2, 15.0, 0.05), (3e-3, 8.0, 0.05), (3e-3, 15.0, 0.05), (3e-3, 15.0, 0.1), (3e-3, 30.0, 0.05), (1e-3, 15.0, 0.05)):
        bg = PolyQ(3.0, match_fac=max(4.0 * fac, min(400.0, 1.2 / kt)))
        d = drive(bg, K3f, kt, fac, squeeze=sq, q=3.0)
        wa = window_analysis(d)
        kL = sq * kt / bg.eta_B
        u_m = [(y[0][2] - 1j * y[1][2]) / np.sqrt(2 * kk) for y, kk in zip([pl_ic(bg, kk, 3.0) for kk in d["ks"]], d["ks"])]
        f_before = E.fnl_of(d["Ic"], u_m)
        out["falsifier"]["rows"].append(dict(k_etaB=kt, T=fac, squeeze=sq, f_total=d["f_total"], dev=d["f_total"] + 1.25,
                                             f_before_at_match=f_before, wronskian_dev=d["wronskian_dev"], window=wa))
        log("   k eta_B %-6g T %-4g squeeze %-5g  f_total %+.6f  (f + 5/4 = %+.1e)   f_before(match) %+.5f   wronskian dev %.1e" %
            (kt, fac, sq, d["f_total"], d["f_total"] + 1.25, f_before, d["wronskian_dev"]))
        report("      q = 3", d, wa)
    eps = 4.0 / 3.0
    out["falsifier"]["f_before_closed_form_PSU"] = 5.0 / 12.0 * (-eps**2 + 6 * eps - 12)
    log("   P-SU closed form for the contracting phase at eps = 4/3, mu = 0: (5/12)(-eps^2 + 6 eps - 12) = %+.5f" % out["falsifier"]["f_before_closed_form_PSU"])

    out["runtime_s"] = time.time() - t0
    log("\nruntime %.0f s" % out["runtime_s"])
    json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=1, default=float)
    open(os.path.join(HERE, "row28_check.log"), "w").write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
