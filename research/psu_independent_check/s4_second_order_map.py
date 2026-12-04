#!/usr/bin/env python3
"""
P-SU independent check, part 4: the second-order map between delta N_c and
zeta, and the closure  f_deltaN = f_inin / lambda + f_map.

The paper's second-order claim is that the separate-universe value (-5) and the
in-in value of zeta (-35/16 + 15/16 mu^2 for a matter-like contraction) are
related by an exact change of variable.  Parts 2 and 3 computed the two ends
independently.  This part computes the map itself, numerically, from the exact
worldline identity

   delta N_c(x_i) = zeta(t_f, x(t_f)) - (1/3) int dt  d_i N^i (t, x(t)),
   dx^i/dt = -N^i,

which only needs d_i N^i to second order.  That is obtained by solving the ADM
Hamiltonian and momentum constraints at second order numerically, with the
same nilpotent book-keeping as part 3 (no symbolic algebra, none of the repo's
kernels):

   H-constraint:  R3 - (E^i_j E^j_i - E^2)/N^2 - phidot^2/N^2 - 2V = 0
   M-constraint:  D_i [ (E^i_j - delta^i_j E)/N ] = 0

For two growing super-Hubble modes zeta_a = g(t) e^{i k_a x} the coefficient of
s_a s_b in delta N_c is Q(k_a,k_b) = K_bulk + displacement terms, and for
X = lambda zeta + (quadratic), the bispectrum of X gives

   f_map = (5 / (6 lambda^2)) * sum_pairs Q(a,b) P_a P_b / sum_pairs P_a P_b .

Self-checks printed: the first-order constraints vanish identically with the
linear solutions used (so the vertex inputs of part 3 are verified too).
"""
import json, math
import numpy as np
from s3_inin_raw_adm import Nil, nexp, ninv1p, PowerLaw, bispectrum, squeezed, paper_inin, richardson


def second_order_divN(a, H, eps, kA, kB, gA, gdA, gB, gdB):
    """Returns (divN at O(s_A s_B), first-order residuals) on a time grid.
    g*, gd* : mode amplitude and its cosmic-time derivative."""
    kvecs = [np.asarray(kA, float), np.asarray(kB, float), np.array([1.0, 0.0, 0.0])]
    zero = np.zeros_like(a)
    zb, zd = [gA, gB, zero], [gdA, gdB, zero]
    k2 = [float(np.dot(k, k)) for k in kvecs]
    q = kvecs[0] + kvecs[1]
    q2 = float(np.dot(q, q))
    zeta, zdot = Nil.lin(zb), Nil.lin(zd)
    psi = [-zb[m] / H - a * a * eps * zd[m] / k2[m] for m in range(3)]
    dz = [Nil.lin([1j * kvecs[m][i] * zb[m] for m in range(3)]) for i in range(3)]
    d2z = Nil.lin([-k2[m] * zb[m] for m in range(3)])
    dpsi = [Nil.lin([1j * kvecs[m][i] * psi[m] for m in range(3)]) for i in range(3)]
    d2psi = Nil.lin([-k2[m] * psi[m] for m in range(3)])
    ddpsi = [[Nil.lin([-kvecs[m][i] * kvecs[m][j] * psi[m] for m in range(3)])
              for j in range(3)] for i in range(3)]
    alpha = zdot * (1.0 / H)
    Ninv = ninv1p(alpha)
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
    Ninv2 = Ninv * Ninv
    phidot2 = 2.0 * eps * H * H
    V = (3.0 - eps) * H * H
    ham = R3 - Ninv2 * EE - Ninv2 * phidot2 - 2.0 * V
    # T^i_j = (E^i_j - delta^i_j E)/N
    T = [[None] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            X = w * M[i][j]
            if i == j:
                X = X - theta * 2.0 - w * trM
            T[i][j] = Ninv * X
    trT = T[0][0] + T[1][1] + T[2][2]
    Sj, res1 = [], 0.0
    for j in range(3):
        conn = (dz[0] * T[0][j] + dz[1] * T[1][j] + dz[2] * T[2][j]) * 3.0 - dz[j] * trT
        div2 = sum(1j * q[i] * T[i][j].c[3] for i in range(3))
        Sj.append(div2 + conn.c[3])
        # first-order momentum constraint for mode A alone (must vanish)
        r1 = sum(1j * kvecs[0][i] * T[i][j].c[1] for i in range(3)) + conn.c[1]
        res1 = max(res1, float(np.max(np.abs(r1) / (np.abs(H * kvecs[0][j] * gdA / H) + 1e-300)))
                   if kvecs[0][j] != 0 else 0.0)
    resH = float(np.max(np.abs(ham.c[1]) / (np.abs(4 * eps * H * gdA) + 1e-300)))
    res0 = float(np.max(np.abs(ham.c[0]) / np.abs(H * H)))
    SH = ham.c[3]
    alpha2 = 1j * (q[0] * Sj[0] + q[1] * Sj[1] + q[2] * Sj[2]) / (2.0 * H * q2)
    psi2 = -a * a * (SH + (4.0 * eps - 12.0) * H * H * alpha2) / (4.0 * H * q2)
    divN2 = (-q2 * psi2 + (zeta * d2psi * (-2.0) - dzdpsi * 2.0).c[3]) / (a * a)
    return divN2, (res0, resH, res1)


def Q_pair(bg, kA, kB, tau_i, tau_f, npan_per_decade=4, ngl=24):
    """Coefficient of s_A s_B in delta N_c for unit growing modes at t_f.
    Returns Q for the initial- and the final-position label."""
    eps, p = bg.eps, bg.p
    n = 2.0 * bg.nu
    kA, kB = np.asarray(kA, float), np.asarray(kB, float)
    kk = [float(np.dot(kA, kA)), float(np.dot(kB, kB))]
    dot = float(np.dot(kA, kB))
    yf, yi = -tau_f, -tau_i
    # Gauss-Legendre in u = ln(-tau)
    ndec = math.log10(yi / yf)
    npan = max(4, int(math.ceil(ndec * npan_per_decade)))
    edges = np.linspace(math.log(yf), math.log(yi), npan + 1)
    x, wt = np.polynomial.legendre.leggauss(ngl)
    u = np.concatenate([0.5 * (b - a_) * x + 0.5 * (b + a_) for a_, b in zip(edges[:-1], edges[1:])])
    wu = np.concatenate([0.5 * (b - a_) * wt for a_, b in zip(edges[:-1], edges[1:])])
    y = np.exp(u)
    tau = -y
    a = bg.a(tau)
    H = bg.H(tau)
    dt = a * y * wu                        # dt = a dtau, |dtau| = y du, time runs toward tau_f
    g = (y / yf) ** (-n)
    gp = n * g / y                         # dg/dtau  (tau = -y)
    gd = gp / a
    divN2, resid = second_order_divN(a, H, eps, kA, kB, g, gd, g, gd)
    K_bulk = -(1.0 / 3.0) * np.sum(dt * divN2)

    def Psi(m, yy):
        """int_{tau_i}^{tau} a^{-2} psi_m dt' , psi_m = -g/H - a^2 eps gdot/k_m^2 (closed form)."""
        G1 = yf ** n * (yy ** (2 - n) - yi ** (2 - n)) / (2 - n)
        gy, gi = (yy / yf) ** (-n), (yi / yf) ** (-n)
        return -(1.0 / p) * G1 - (eps / kk[m]) * (gy - gi)

    def dN1(m):
        psi_m = -g / H - a * a * eps * gd / kk[m]
        return -kk[m] * psi_m / (a * a)

    PA, PB = Psi(0, y), Psi(1, y)
    PAf, PBf = Psi(0, yf), Psi(1, yf)
    term1 = dot * (PAf + PBf)
    term2_init = -(1.0 / 3.0) * dot * np.sum(dt * (PA * dN1(1) + PB * dN1(0)))
    term2_fin = -(1.0 / 3.0) * dot * np.sum(dt * ((PA - PAf) * dN1(1) + (PB - PBf) * dN1(0)))
    return (K_bulk + term1 + term2_init).real, (K_bulk + term2_fin).real, resid, \
        max(abs(K_bulk.imag), abs(np.imag(term2_init)))


def f_map(bg, kvecs, tau_i, tau_f, **kw):
    lam = 1.0 - bg.eps / 3.0
    n = 2.0 * bg.nu
    P = [float(np.linalg.norm(k)) ** (-n) for k in kvecs]
    num_i = num_f = den = 0.0
    worst = (0.0, 0.0, 0.0)
    for a_, b_ in ((0, 1), (0, 2), (1, 2)):
        qi, qf, resid, im = Q_pair(bg, kvecs[a_], kvecs[b_], tau_i, tau_f, **kw)
        num_i += qi * P[a_] * P[b_]
        num_f += qf * P[a_] * P[b_]
        den += P[a_] * P[b_]
        worst = tuple(max(x, y) for x, y in zip(worst, resid))
    c = 5.0 / (6.0 * lam * lam)
    return c * num_i / den, c * num_f / den, worst


def paper_fmap_fin(eps, mu):
    return -5.0 * eps / 4.0 * (1 - mu * mu)


def paper_fmap_init(eps, mu):
    ns1 = 2.0 * (2 * eps - 3) / (eps - 1)
    return paper_fmap_fin(eps, mu) + 5 * eps / (4 * (3 - eps)) * (1 - 3 * mu * mu + ns1 * mu * mu)


def main():
    res = {"map": [], "closure": [], "convergence": []}
    kS = 1.0
    print("== second-order map from the numerically solved ADM constraints (kL/kS = 1e-3) ==")
    print(" eps   mu    f_map^init(num)  paper        f_map^fin(num)  paper       constraint residuals (0th,H1,M1)")
    for eps in (1.35, 1.5, 1.8):
        bg = PowerLaw(eps)
        for mu in (0.0, 0.5, 1.0):
            kv = squeezed(1e-3 * kS, kS, mu)
            fi, ff, resid = f_map(bg, kv, -1e-2, -1e-6)
            res["map"].append(dict(eps=eps, mu=mu, f_init=fi, f_fin=ff,
                                   paper_init=paper_fmap_init(eps, mu),
                                   paper_fin=paper_fmap_fin(eps, mu), residuals=resid))
            print(" %.2f  %.1f   %+.7f     %+.7f   %+.7f    %+.7f   %.0e %.0e %.0e" % (
                eps, mu, fi, paper_fmap_init(eps, mu), ff, paper_fmap_fin(eps, mu), *resid))

    print("\n== matter contraction: convergence of f_map^init(mu=0.5) ==")
    bg = PowerLaw(1.5)
    print(" kL/kS  kS|tau_i| kS|tau_f|  pan/dec ngl   f_map^init     f_map^fin")
    for ratio, xi, xf, npd, ngl in ((1e-3, 1e-2, 1e-6, 4, 24), (1e-2, 1e-2, 1e-6, 4, 24),
                                    (1e-4, 1e-2, 1e-6, 4, 24), (1e-3, 1e-1, 1e-6, 4, 24),
                                    (1e-3, 1e-3, 1e-6, 4, 24), (1e-3, 1e-2, 1e-4, 4, 24),
                                    (1e-3, 1e-2, 1e-8, 4, 24), (1e-3, 1e-2, 1e-6, 8, 24),
                                    (1e-3, 1e-2, 1e-6, 4, 40)):
        fi, ff, _ = f_map(bg, squeezed(ratio * kS, kS, 0.5), -xi, -xf, npan_per_decade=npd, ngl=ngl)
        res["convergence"].append(dict(ratio=ratio, xi=xi, xf=xf, npd=npd, ngl=ngl, f_init=fi, f_fin=ff))
        print(" %.0e  %.0e     %.0e      %d      %d   %+.8f   %+.8f" % (ratio, xi, xf, npd, ngl, fi, ff))

    print("\n== CLOSURE: f_inin(num, part 3)/lambda + f_map(num, this part)  vs  separate universe ==")
    print(" eps   mu    f_inin(num)   lambda   f_map^init    SUM(init)    [sep.-univ. -5]   SUM(fin)     paper fin-label")
    xs_by_eps = {1.35: (4e-2, 3e-2), 1.5: (3e-3, 1e-3), 1.8: (1e-4, 1e-5)}
    for eps in (1.35, 1.5, 1.8):
        bg = PowerLaw(eps)
        lam = 1 - eps / 3
        q = min(2.0, 2 * bg.nu)
        ns1 = 2.0 * (2 * eps - 3) / (eps - 1)
        for mu in (0.0, 0.25, 0.5, 0.75, 1.0):
            kv = squeezed(1e-3 * kS, kS, mu)
            xs = xs_by_eps[eps]
            fin = richardson(xs, [bispectrum(bg, kv, -x)[0] for x in xs], q)
            fi, ff, _ = f_map(bg, kv, -1e-2, -1e-6)
            paper_fin = 5 * (eps * (ns1 + 1 - 4) * mu * mu - 3 * eps + 12) / (4 * (eps - 3))
            res["closure"].append(dict(eps=eps, mu=mu, f_inin=fin, lam=lam, f_map_init=fi,
                                       f_map_fin=ff, sum_init=fin / lam + fi,
                                       sum_fin=fin / lam + ff, paper_fin_label=paper_fin))
            print(" %.2f  %.2f  %+.7f   %.4f   %+.7f   %+.7f                    %+.7f   %+.7f" % (
                eps, mu, fin, lam, fi, fin / lam + fi, fin / lam + ff, paper_fin))
    with open("results/s4_second_order_map.json", "w") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main()
