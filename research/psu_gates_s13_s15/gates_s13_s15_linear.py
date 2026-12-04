#!/usr/bin/env python3
"""
P-SU gates S13 / S15: the linear map with a non-zero long mode on the initial slice.

Convention under test (the paper's Sec. II): Sigma_i is a FLAT (zeta-free metric)
super-Hubble slice; zeta_L(t_i) is NOT required to vanish.  Then the threading
identity gives  delta N_c = zeta_f - (1/3) int_{t_i}^{t_f} eps zeta_dot dt  for ANY
initial data, and

  (S15) constant eps, zeta = C + G (G growing, g = G_f/zeta_f, G_i/G_f -> 0):
        I = eps g  =>  lambda_g = 1 - eps g / 3      (paper's A5 value)
        referee alternative (comoving Sigma_i): g (1 - eps/3)
  (S13) USR, eps = eps_s x^-6, zeta = zeta_s[(1-b) + b x^3], x = a/a_s:
        I = sqrt(eps_s eps_f) * b (1 - x^-3) / (b + (1-b) x^-3)
          = sqrt(eps_s eps_f) - eps_f / b + O(eps_f x^-3)
        printed lambda_USR = 1 + eps_f/3 - sqrt(eps_s eps_f)/3 is the b = 1 case
        (pure a^3 mode starting from zeta_s); the leading sqrt term is b-independent.

Part A: exact sympy for both closed forms.
Part B: delta N measured directly from the NONLINEAR homogeneous equations
        (machinery of research/psu_independent_check/s1_linear_map.py, imported),
        no threading identity used, against each prediction.
"""
import sys, os, json, math
import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "psu_independent_check"))
from s1_linear_map import Model, rhs_full, compare  # noqa: E402

out = {}
# ---------------------------------------------------------------- Part A
x, b, es, ep, G, C, Gf, Gi = sp.symbols("x b eps_s eps G C G_f G_i", positive=True)
X = sp.symbols("X", positive=True)
# constant eps admixture: int eps d zeta = eps (G_f - G_i)
dN = (C + Gf) - ep * (Gf - Gi) / 3
lam_g = sp.simplify((dN / (C + Gf)).subs(Gi, 0).subs(C, Gf * (1 - sp.Symbol("g")) / sp.Symbol("g")))
out["A_lambda_g"] = str(sp.simplify(lam_g))
# USR
zeta = (1 - b) + b * x**3
Iusr = sp.integrate(es * x**-6 * sp.diff(zeta, x), (x, 1, X)) / zeta.subs(x, X)
epsf = es * X**-6
Iusr_s = sp.simplify(Iusr)
lead = sp.series(Iusr.subs(X, 1 / sp.Symbol("u")), sp.Symbol("u"), 0, 7).removeO()
out["A_I_usr_exact"] = str(Iusr_s)
out["A_I_usr_b1"] = str(sp.simplify(Iusr.subs(b, 1) - (sp.sqrt(es * epsf) - epsf)))  # expect 0
out["A_I_usr_expansion_u=1/X"] = str(sp.simplify(sp.expand(lead)))
print("Part A  lambda_g =", out["A_lambda_g"])
print("Part A  USR I(b=1) - [sqrt(eps_s eps_f) - eps_f] =", out["A_I_usr_b1"])
print("Part A  USR I expansion in u=a_s/a:", out["A_I_usr_expansion_u=1/X"])

# ---------------------------------------------------------------- Part B
def run(m, y0, lna_end, k, H_i, fdscale):
    ev = lambda t, y, m, k: y[2] - lna_end
    ev.terminal = True
    T = 1e4 / abs(H_i)
    sol = solve_ivp(rhs_full, (0.0, math.copysign(T, 1)), y0, args=(m, k), method="DOP853",
                    rtol=1e-12, atol=1e-16, events=ev)
    assert sol.success and sol.t_events[0].size == 1, sol.message
    return sol.y[:, -1]

res_c = []
print("\n== constant-eps contraction, super-Hubble data zeta_i = C + G_i on a flat Sigma_i ==")
print(" eps   g_target  growth  dN/zeta_f      1-I/3(exact)   1-eps*g/3     g(1-eps/3)   |dN-pred_exact|  |dN-lambda_g|")
for eps in (1.2, 1.5, 2.0):
    for g_t in (0.0, 0.25, 0.5, 1.0):
        growth = 1e4
        H_i = -1.0
        c = math.sqrt(2 * eps)
        V0 = (3 - eps) * H_i**2
        m = Model(lambda ph, V0=V0, c=c: V0 * math.exp(-c * ph),
                  lambda ph, V0=V0, c=c: -c * V0 * math.exp(-c * ph), -1)
        pi_i = c * H_i                       # dphi/dN = sqrt(2 eps)
        # growing mode G ~ a^-(3-eps); C chosen so G_f/zeta_f = g_t
        Gi = 1.0 / growth
        Cc = (1 - g_t) / g_t if g_t > 0 else 1.0
        if g_t == 0.0:
            Gi = 0.0
        lna_end = -math.log(growth) / (3 - eps)
        k = 1e-7
        y0 = [0.0, pi_i, 0.0, Cc + Gi, 0.0, -(3 - eps) * H_i * Gi, 0.0, 0.0, 0.0]
        yf = run(m, y0, lna_end, k, H_i, 1.0)
        left = abs(pi_i)
        r = compare(m, k, np.array(y0), yf, 1e-6, 1e-6 * left)
        zf = r["zeta_f"][0]
        g = (zf - Cc) / zf if g_t > 0 else 0.0
        dn = r["deltaN_over_zeta_f"][0]
        lg = 1 - eps * g / 3
        alt = g * (1 - eps / 3)
        row = dict(eps=eps, g=g, growth=growth, dN_over_zeta_f=dn,
                   pred_exact=r["paper_pred_1_minus_I_over_3"][0], lambda_g=lg,
                   referee_alt=alt, dev_exact=abs(dn - r["paper_pred_1_minus_I_over_3"][0]),
                   dev_lambda_g=abs(dn - lg), dev_alt=abs(dn - alt), fd_err=r["fd_err"])
        res_c.append(row)
        print(" %.1f   %.2f    %.0e  %+.8f   %+.8f    %+.8f   %+.8f   %.1e          %.1e" % (
            eps, g, growth, dn, row["pred_exact"], lg, alt, row["dev_exact"], row["dev_lambda_g"]))
out["B_constant_eps"] = res_c

res_u = []
print("\n== USR (V=const), data zeta_i = 1, zeta_dot_i/H_i = 3b on a flat Sigma_i at a_s ==")
print(" eps_s   dN  b     I(num)        I_closed(b)    sqrt(es ef)-ef   sqrt(es ef)-ef/b  1-I/3 vs dN/zeta_f")
for eps_s in (1e-4, 1e-3):
    for dNe in (2.0, 3.0):
        for bb in (0.25, 0.5, 1.0):
            V0 = 3.0
            m = Model(lambda ph: V0, lambda ph: 0.0, +1)
            pi_i = -math.sqrt(2 * eps_s * V0 / (3 - eps_s))
            H_i = m.H(0.0, pi_i)
            k = 1e-5 * H_i
            y0 = [0.0, pi_i, 0.0, 1.0, 0.0, 3 * bb * H_i, 0.0, 0.0, 0.0]
            ev = lambda t, y, m, k: y[2] - dNe
            ev.terminal = True
            sol = solve_ivp(rhs_full, (0.0, 10 * dNe / H_i), y0, args=(m, k), method="DOP853",
                            rtol=1e-12, atol=1e-16, events=ev)
            yf = sol.y[:, -1]
            eps_f = 0.5 * yf[1]**2 / m.H(yf[0], yf[1])**2
            left = abs(yf[1]) / (3.0 * m.H(yf[0], yf[1]))
            r = compare(m, k, np.array(y0), yf, 2e-2 * left, 2e-2 * abs(yf[1]))
            Xf = math.exp(dNe)
            Icl = math.sqrt(eps_s * eps_f) * bb * (1 - Xf**-3) / (bb + (1 - bb) * Xf**-3)
            row = dict(eps_s=eps_s, eps_f=eps_f, dN=dNe, b=bb, I_num=r["I"][0], I_closed=Icl,
                       printed=math.sqrt(eps_s * eps_f) - eps_f,
                       lead_b=math.sqrt(eps_s * eps_f) - eps_f / bb,
                       dN_over_zeta_f=r["deltaN_over_zeta_f"][0],
                       pred=r["paper_pred_1_minus_I_over_3"][0],
                       rel_dev_identity=r["rel_diff_deltaN_vs_paper"], fd_err=r["fd_err"])
            res_u.append(row)
            print(" %.0e  %.0f  %.2f  %+.6e  %+.6e  %+.6e  %+.6e  %.1e" % (
                eps_s, dNe, bb, row["I_num"], Icl, row["printed"], row["lead_b"], row["rel_dev_identity"]))
out["B_usr"] = res_u
with open(os.path.join(os.path.dirname(__file__), "results", "gates_s13_s15_linear.json"), "w") as fh:
    json.dump(out, fh, indent=1)
