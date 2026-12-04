#!/usr/bin/env python3
"""
P-SU independent check, part 3: the tree-level in-in bispectrum of Maldacena's
zeta for a constant-eps single scalar field (c_s = 1), computed numerically
from the UN-REDUCED ADM action.

Why un-reduced.  The standard route integrates the cubic action by parts,
drops boundary terms and compensates with a field redefinition; in a
non-attractor (zeta_dot != 0 outside the horizon) every one of those steps
matters, and the repo's own derivation went through that algebra.  Here none
of it is used.  The cubic vertex is obtained by expanding

  L = (1/2) sqrt(h) [ N R3 + (E_ij E^ij - E^2)/N + phidot^2/N - 2 N V ]

(8 pi G = 1, comoving gauge, h_ij = a^2 e^{2 zeta} delta_ij) with the linear
constraint solutions N = 1 + zeta_dot/H, N_i = d_i psi,
psi = -zeta/H + chi, d^2 chi = a^2 eps zeta_dot, to third order NUMERICALLY:
the three external plane waves carry nilpotent book-keeping parameters
s_1, s_2, s_3 (s_a^2 = 0) and the coefficient of s_1 s_2 s_3 is the fully
symmetrised vertex.  No integration by parts, no boundary term, no field
redefinition, no slow-roll expansion.  H_int = -L_3 at this order, so

  B(k1,k2,k3) = -2 Im[ prod_a u_a(tau_f) * int dtau a(tau) L3(ubar_1,ubar_2,ubar_3) ]

with u_k the Bunch-Davies mode (Hankel function) and ubar its conjugate
continuation.  The time integral is done on the rotated contour
tau = tau_f + i s, s in [0, inf), where the integrand decays like
exp(-(k1+k2+k3) s): this implements the i-epsilon prescription exactly.

  f_NL = (5/6) B / (P1 P2 + P2 P3 + P3 P1),   P_a = |u_a(tau_f)|^2.

Background: a = (-tau)^p, p = 1/(eps-1), tau < 0.  eps < 1 is power-law
inflation (attractor, CONTROL: Maldacena's consistency relation
f_NL^sq = (5/12)(1 - n_s) = 5 eps / (6 (1 - eps)) must come out, isotropic,
at every eps).  eps > 1 is a contraction; eps = 3/2 is the matter-like case.
"""
import json, math, sys
import numpy as np
from scipy.special import hankel1, hankel2, h1vp, h2vp


# ------------------------------------------------------------ nilpotent algebra
class Nil:
    """Polynomial in s1,s2,s3 truncated by s_a^2 = 0.  c[mask], mask in 0..7."""
    __slots__ = ("c",)
    __array_ufunc__ = None          # make numpy defer to Nil.__radd__/__rmul__

    def __init__(self, c):
        self.c = c

    @staticmethod
    def lin(vals):
        c = [0.0] * 8
        for a in range(3):
            c[1 << a] = vals[a]
        return Nil(c)

    def __add__(self, o):
        if isinstance(o, Nil):
            return Nil([x + y for x, y in zip(self.c, o.c)])
        c = list(self.c)
        c[0] = c[0] + o
        return Nil(c)
    __radd__ = __add__

    def __neg__(self):
        return Nil([-x for x in self.c])

    def __sub__(self, o):
        return self + (-o)

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        if not isinstance(o, Nil):
            return Nil([x * o for x in self.c])
        out = [0.0] * 8
        for S in range(8):
            acc = 0.0
            T = S
            while True:
                acc = acc + self.c[T] * o.c[S ^ T]
                if T == 0:
                    break
                T = (T - 1) & S
            out[S] = acc
        return Nil(out)
    __rmul__ = __mul__


def nexp(X):          # X has no s^0 part
    X2 = X * X
    return 1.0 + X + X2 * 0.5 + (X2 * X) * (1.0 / 6.0)


def ninv1p(X):        # 1/(1+X), X has no s^0 part
    X2 = X * X
    return 1.0 - X + X2 - X2 * X


# ------------------------------------------------------------------ the vertex
def L3_adm(a, H, eps, kvecs, zb, zd):
    """Coefficient of s1 s2 s3 in the ADM Lagrangian density.
    a, H: (complex) arrays; kvecs[a]: 3-vectors; zb[a], zd[a]: mode and its
    cosmic-time derivative on the same grid."""
    k2 = [float(np.dot(k, k)) for k in kvecs]
    zeta = Nil.lin(zb)
    zdot = Nil.lin(zd)
    psi = [-zb[m] / H - a * a * eps * zd[m] / k2[m] for m in range(3)]
    dz = [Nil.lin([1j * kvecs[m][i] * zb[m] for m in range(3)]) for i in range(3)]
    d2z = Nil.lin([-k2[m] * zb[m] for m in range(3)])
    dpsi = [Nil.lin([1j * kvecs[m][i] * psi[m] for m in range(3)]) for i in range(3)]
    ddpsi = [[Nil.lin([-kvecs[m][i] * kvecs[m][j] * psi[m] for m in range(3)])
              for j in range(3)] for i in range(3)]
    alpha = zdot * (1.0 / H)
    Ninv = ninv1p(alpha)
    Nlap = 1.0 + alpha
    e3z = nexp(zeta * 3.0)
    em2z = nexp(zeta * (-2.0))
    gradsq = dz[0] * dz[0] + dz[1] * dz[1] + dz[2] * dz[2]
    R3 = (em2z * (d2z * 2.0 + gradsq)) * (-2.0 / (a * a))
    theta = H + zdot
    dzdpsi = dz[0] * dpsi[0] + dz[1] * dpsi[1] + dz[2] * dpsi[2]
    M = [[None] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(i, 3):
            Mij = -ddpsi[i][j] + dpsi[i] * dz[j] + dpsi[j] * dz[i]
            if i == j:
                Mij = Mij - dzdpsi
            M[i][j] = M[j][i] = Mij
    trM = M[0][0] + M[1][1] + M[2][2]
    MM = None
    for i in range(3):
        for j in range(3):
            t = M[i][j] * M[i][j]
            MM = t if MM is None else MM + t
    w = em2z * (1.0 / (a * a))
    EE = (theta * theta) * (-6.0) - (theta * (w * trM)) * 4.0 + (w * w) * (MM - trM * trM)
    phidot2 = 2.0 * eps * H * H
    V = (3.0 - eps) * H * H
    bracket = Nlap * R3 + Ninv * EE + Ninv * phidot2 - Nlap * (2.0 * V)
    L = (e3z * bracket) * (0.5 * a ** 3)
    return L.c[7]


# --------------------------------------------------------------- mode functions
class PowerLaw:
    """a = (-tau)^p, p = 1/(eps-1).  Analytic in tau (principal branches)."""

    def __init__(self, eps):
        self.eps = eps
        self.p = 1.0 / (eps - 1.0)
        self.nu = abs(self.p - 0.5)
        self.C = math.sqrt(math.pi) / 2.0 / math.sqrt(2.0 * eps)

    def a(self, tau):
        return (-tau) ** self.p

    def H(self, tau):
        return self.p / (tau * self.a(tau))

    def u(self, k, tau):
        """Bunch-Davies zeta mode (real tau)."""
        return self.C * (-tau) ** (0.5 - self.p) * hankel1(self.nu, -k * tau)

    def ubar(self, k, tau):
        """conj(u) continued analytically; returns (ubar, d ubar/dt)."""
        p, nu = self.p, self.nu
        w = -k * tau
        h = hankel2(nu, w)
        hp = h2vp(nu, w)
        ub = self.C * (-tau) ** (0.5 - p) * h
        dub = self.C * (-(0.5 - p) * (-tau) ** (-0.5 - p) * h - k * (-tau) ** (0.5 - p) * hp)
        return ub, dub / self.a(tau)


def contour_nodes(tau_f, K, ngl=32, ratio=1.4, smax_K=60.0):
    """Gauss-Legendre panels in s on tau = tau_f + i s; panel width grows
    geometrically with the distance to the singularity at tau = 0."""
    edges = [0.0]
    width = 0.4 * abs(tau_f)
    smax = smax_K / K
    while edges[-1] < smax:
        edges.append(edges[-1] + width)
        width *= ratio
    x, wt = np.polynomial.legendre.leggauss(ngl)
    s_all, w_all = [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        s_all.append(0.5 * (hi - lo) * x + 0.5 * (hi + lo))
        w_all.append(0.5 * (hi - lo) * wt)
    return np.concatenate(s_all), np.concatenate(w_all)


def bispectrum(bg, kvecs, tau_f, **quad):
    ks = [float(np.linalg.norm(k)) for k in kvecs]
    s, wt = contour_nodes(tau_f, sum(ks), **quad)
    tau = tau_f + 1j * s
    a, H = bg.a(tau), bg.H(tau)
    zb, zd = [], []
    for k in ks:
        ub, dub = bg.ubar(k, tau)
        zb.append(ub)
        zd.append(dub)
    L3 = L3_adm(a, H, bg.eps, kvecs, zb, zd)
    integral = -1j * np.sum(wt * a * L3)          # dtau = i ds, from s=inf to 0
    uf = [bg.u(k, tau_f) for k in ks]
    B = -2.0 * (uf[0] * uf[1] * uf[2] * integral).imag
    P = [abs(x) ** 2 for x in uf]
    fnl = (5.0 / 6.0) * B / (P[0] * P[1] + P[1] * P[2] + P[2] * P[0])
    cancel = abs(B) / (2.0 * abs(uf[0] * uf[1] * uf[2]) * np.sum(wt * np.abs(a * L3)))
    return fnl, cancel


def squeezed(kL, kS, mu):
    kl = kL * np.array([mu, math.sqrt(max(0.0, 1 - mu * mu)), 0.0])
    n = np.array([1.0, 0.0, 0.0])
    return [kl, kS * n - 0.5 * kl, -kS * n - 0.5 * kl]


def equilateral(k):
    return [k * np.array([1.0, 0, 0]), k * np.array([-0.5, math.sqrt(3) / 2, 0]),
            k * np.array([-0.5, -math.sqrt(3) / 2, 0])]


# -------------------------------------------------------------------- paper formulae
def paper_inin(eps, mu):
    ns1 = 2.0 * (2 * eps - 3) / (eps - 1)
    return 5.0 / 12.0 * (eps ** 2 * mu ** 2 - eps ** 2 + 6 * eps - 12 - eps * ns1 * mu ** 2)


def richardson(xs, fs, q):
    """Remove the leading x^q late-time correction using the last two points."""
    r = (xs[-2] / xs[-1]) ** q
    return (fs[-1] * r - fs[-2]) / (r - 1.0)


def late_limit(bg, kfun, xs, q):
    fs, cs = [], []
    for x in xs:
        f, c = bispectrum(bg, kfun(), -x)
        fs.append(f)
        cs.append(c)
    return fs, cs, richardson(xs, fs, q)


def main():
    res = {"control_powerlaw_inflation": [], "contraction_squeezed": [],
           "matter_convergence": [], "matter_other_shapes": {}}
    kS = 1.0
    print("== CONTROL: power-law inflation (attractor), squeezed limit kL/kS=1e-3 ==")
    print("   expect Maldacena consistency relation 5 eps/(6(1-eps)), isotropic, exact in eps")
    print(" eps    mu    kS|tau_f| list        f_NL at each tau_f                 extrap(x^2)     exact         abs.err   worst-cancel")
    for eps, xs in ((0.05, (2e-2, 1e-2)), (0.1, (2e-2, 1e-2)), (0.3, (4e-2, 2e-2)),
                    (0.5, (2e-1, 1e-1))):
        bg = PowerLaw(eps)
        exact = 5 * eps / (6 * (1 - eps))
        for mu in (0.0, 0.5, 1.0):
            fs, cs, fx = late_limit(bg, lambda: squeezed(1e-3 * kS, kS, mu), xs, 2.0)
            res["control_powerlaw_inflation"].append(
                dict(eps=eps, mu=mu, xs=list(xs), f=fs, f_extrap=fx, exact=exact, cancellation=cs))
            print(" %.2f  %.1f   %-18s  %-34s %+.8f  %+.8f  %+.1e  %.0e" % (
                eps, mu, str(xs), " ".join("%+.7f" % f for f in fs), fx, exact, fx - exact, min(cs)))

    print("\n== constant-eps CONTRACTION, squeezed limit ==")
    print("   late-time correction ~ x^q, q = min(2, 2 nu), removed by Richardson in x = kS|tau_f|;")
    print("   for 2 nu < 2 the squeezed limit itself converges only as (kL/kS)^(2 nu) (the P_S P_S")
    print("   term of the bispectrum), removed by a second Richardson step in kL/kS.")
    print(" eps   nu     mu    per-ratio x-extrapolated values          squeezed limit  paper in-in    diff      worst-cancel")
    cases = ((1.25, (2.0e-1, 1.4e-1), (1e-2,)), (1.35, (4e-2, 3e-2), (1e-3,)),
             (1.5, (3e-3, 1e-3), (1e-3,)), (1.8, (1e-4, 1e-5), (1e-3,)),
             (2.0, (1e-5, 1e-6), (1e-3, 1e-5)), (2.5, (1e-11, 1e-12), (1e-6, 1e-9)))
    for eps, xs, ratios in cases:
        bg = PowerLaw(eps)
        q = min(2.0, 2 * bg.nu)
        for mu in (0.0, 0.5, 1.0):
            per, cmin = [], 1.0
            for ratio in ratios:
                fs, cs, fx = late_limit(bg, lambda: squeezed(ratio * kS, kS, mu), xs, q)
                per.append(fx)
                cmin = min(cmin, min(cs))
            flim = per[0] if len(per) == 1 else richardson(ratios, per, 2 * bg.nu)
            pf = paper_inin(eps, mu)
            res["contraction_squeezed"].append(
                dict(eps=eps, nu=bg.nu, mu=mu, xs=list(xs), ratios=list(ratios),
                     f_per_ratio=per, f_limit=flim, paper=pf, cancellation=cmin))
            print(" %.2f  %.3f  %.1f   %-38s %+.7f      %+.7f  %+.1e  %.0e" % (
                eps, bg.nu, mu, " ".join("%+.7f" % f for f in per), flim, pf, flim - pf, cmin))

    print("\n== matter contraction (eps=3/2): numerical-error checks on the squeezed value ==")
    bg = PowerLaw(1.5)
    print(" kL/kS   kS|tau_f|  ngl ratio smaxK   f(mu=0)        f(mu=1)       [paper -2.1875, -1.25]")
    for ratio, xf, ngl, rr, sm in ((1e-1, 3e-3, 32, 1.4, 60), (1e-2, 3e-3, 32, 1.4, 60),
                                   (1e-3, 3e-3, 32, 1.4, 60), (1e-4, 3e-3, 32, 1.4, 60),
                                   (1e-3, 1e-1, 32, 1.4, 60), (1e-3, 3e-2, 32, 1.4, 60),
                                   (1e-3, 1e-2, 32, 1.4, 60), (1e-3, 1e-3, 32, 1.4, 60),
                                   (1e-3, 3e-3, 48, 1.4, 60), (1e-3, 3e-3, 20, 1.4, 60),
                                   (1e-3, 3e-3, 32, 1.2, 60), (1e-3, 3e-3, 32, 1.4, 120),
                                   (1e-3, 3e-3, 32, 1.4, 30)):
        f0, c0 = bispectrum(bg, squeezed(ratio * kS, kS, 0.0), -xf / kS, ngl=ngl, ratio=rr, smax_K=sm)
        f1, c1 = bispectrum(bg, squeezed(ratio * kS, kS, 1.0), -xf / kS, ngl=ngl, ratio=rr, smax_K=sm)
        res["matter_convergence"].append(dict(ratio=ratio, xf=xf, ngl=ngl, panel_ratio=rr,
                                              smax_K=sm, f_mu0=f0, f_mu1=f1, cancellation=c0))
        print(" %.0e   %.0e     %2d  %.1f  %3d   %+.9f  %+.9f   (cancel %.1e)" %
              (ratio, xf, ngl, rr, sm, f0, f1, c0))

    print("\n== matter contraction: mu-dependence, fit f = A + B mu^2 (kL/kS=1e-3, extrap in x^2) ==")
    mus = np.linspace(0.0, 1.0, 11)
    fx = [late_limit(bg, lambda: squeezed(1e-3 * kS, kS, mu), (3e-3, 1e-3), 2.0)[2] for mu in mus]
    Bc, Ac = np.polyfit(mus ** 2, fx, 1)
    resid = float(np.max(np.abs(Ac + Bc * mus ** 2 - np.array(fx))))
    mono = Ac + Bc / 3.0
    res["matter_mu_fit"] = dict(mus=list(mus), f=fx, A=Ac, B=Bc, max_residual=resid, monopole=mono)
    print(" A = %+.7f (paper -35/16 = %.7f)   B = %+.7f (paper 15/16 = %.7f)" % (Ac, -35 / 16, Bc, 15 / 16))
    print(" monopole A + B/3 = %+.7f (paper -15/8 = -1.875)   max fit residual %.1e" % (mono, resid))

    print("\n== matter contraction: non-squeezed shapes (Cai et al. 2009 printed value vs half) ==")
    fe = late_limit(bg, lambda: equilateral(1.0), (3e-3, 1e-3), 2.0)[2]
    kf = lambda: [np.array([1.0, 0, 0]), np.array([-0.5, 1e-5, 0]), np.array([-0.5, -1e-5, 0])]
    ff = late_limit(bg, kf, (3e-3, 1e-3), 2.0)[2]
    res["matter_other_shapes"] = dict(equilateral=fe, folded=ff,
                                      cai_printed_equilateral=-255 / 64, half_equilateral=-255 / 128,
                                      cai_printed_folded=-9 / 4, half_folded=-9 / 8)
    print(" equilateral f_NL = %+.8f   (Cai printed -255/64 = %.6f ; half = %.6f)" % (fe, -255 / 64, -255 / 128))
    print(" folded      f_NL = %+.8f   (Cai printed -9/4 = -2.25 ; half = -1.125)" % ff)
    with open("results/s3_inin_raw_adm.json", "w") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main()
