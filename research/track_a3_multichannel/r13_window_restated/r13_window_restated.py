#!/usr/bin/env python3
"""r13: the constant-c_s window of the single-field matter bounce, restated as what the
calculation supports -- two separate exclusions and one strongly-coupled gap -- instead of a
single "joint" exclusion.

Inputs (all closed forms already in the paper; nothing fitted):
  r(c_s)            = 24 c_s                                   Li+2016 Eq. (3.18)
  f_pre(c_s)        = -165/16 + 65/(8 c_s^2)                   Li+2016 Eq. (5.1), P ~ X^n line
  Delta_bounce(c_s) = -(5/24) rho_B (6 c_s^2 - 5)/c_s^4        row18b (scheme S1), rho_B = 1 - 2T
  f_after           = T f_pre + Delta_bounce                   T = 0.165 / 0.250 / 0.196
  control criterion : 1.2 |f_NL| zeta_rms <= 1, zeta_rms = sqrt(A_s), A_s = 2.1e-9
Cross-check line (disclosed discrepancy in the printed c_s dependence):
  f_pre^AHK(c_s)    = (5/12)[-6 c_s^2 lam/(M^2H^2) - 15/2 + 9/(4 c_s^2)]   Akama+2019 Eq. (69)
                    = -5/2 + 5/(16 c_s^2) on the same lambda/Sigma = (1-c_s^2)/(6 c_s^2) line
Outputs: results.json.  Pure standard library (no numpy/scipy).  Runtime < 1 s, laptop CPU,
no external data.  The paper's Fig. 1 is drawn by pgfplots from the same closed forms.
"""
import json, os
from fractions import Fraction as F
import math

HERE = os.path.dirname(os.path.abspath(__file__))
A_S = 2.1e-9
ZRMS = math.sqrt(A_S)
R_BK = 0.036
PLANCK95 = (-11.1, 9.3)
PLANCK68 = (-6.0, 4.2)
BG = {"quintin": 0.165, "lqc": 0.250, "poly": 0.196}


def r_of(cs):
    return 24.0 * cs


def f_pre(cs):
    return -165.0 / 16 + 65.0 / (8 * cs**2)


def f_pre_ahk(cs):
    return -5.0 / 2 + 5.0 / (16 * cs**2)


def d_bounce(cs, T):
    return -(5.0 / 24) * (1 - 2 * T) * (6 * cs**2 - 5) / cs**4


def f_after(cs, T):
    return T * f_pre(cs) + d_bounce(cs, T)


def eps_nl(f):
    return 1.2 * abs(f) * ZRMS


def root(fn, lo=1e-4, hi=0.88):
    """Bisection on a sign change (all targets here are monotonic on [lo, hi])."""
    flo, fhi = fn(lo), fn(hi)
    assert flo * fhi < 0, (lo, hi, flo, fhi)
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        fm = fn(mid)
        if flo * fm <= 0:
            hi = mid
        else:
            lo, flo = mid, fm
    return 0.5 * (lo + hi)


out = {"inputs": {"A_s": A_S, "zeta_rms": ZRMS, "r_bound": R_BK, "planck95": PLANCK95,
                  "planck68": PLANCK68, "T": BG}}

# exact c_s = 1 gates (rational arithmetic)
assert F(-165, 16) + F(65, 8) == F(-35, 16)
assert F(5, 12) * (F(-15, 2) + F(9, 4)) == F(-35, 16)
assert F(-5, 2) + F(5, 16) == F(-35, 16)
out["gates"] = {"li_5.1_at_cs1": "-35/16", "ahk_69_at_cs1_lam0": "-35/16", "ahk_69_on_line_at_cs1": "-35/16"}

# (1) tensor bound
cs_t = R_BK / 24
out["tensor"] = {"cs_max": cs_t}

# (2) what the tree-level bispectrum does at and below the tensor-viable edge
out["at_tensor_edge"] = {
    "f_pre": f_pre(cs_t), "eps_nl_pre_only": eps_nl(f_pre(cs_t)),
    "f_pre_ahk": f_pre_ahk(cs_t), "eps_nl_pre_only_ahk": eps_nl(f_pre_ahk(cs_t)),
    "f_after": {b: f_after(cs_t, T) for b, T in BG.items()},
    "eps_nl_after": {b: eps_nl(f_after(cs_t, T)) for b, T in BG.items()},
}

# (3) control floors: eps_nl = 1
floor_pre = root(lambda c: eps_nl(f_pre(c)) - 1)
floor_ahk = root(lambda c: eps_nl(f_pre_ahk(c)) - 1)
floors = {b: root(lambda c, T=T: eps_nl(f_after(c, T)) - 1) for b, T in BG.items()}
out["control_floor"] = {
    "pre_only": {"cs": floor_pre, "r": r_of(floor_pre), "r_over_bound": r_of(floor_pre) / R_BK},
    "pre_only_ahk": {"cs": floor_ahk, "r": r_of(floor_ahk), "r_over_bound": r_of(floor_ahk) / R_BK},
    "with_bounce_S1": {b: {"cs": c, "r": r_of(c), "r_over_bound": r_of(c) / R_BK} for b, c in floors.items()},
}

# (4) Planck edges (upper edge binds: f > 0 through this window)
def edge(fn, hi_val):
    return root(lambda c: fn(c) - hi_val, lo=0.05, hi=0.88)

out["planck_edges"] = {
    "95": {"pre_only": edge(f_pre, PLANCK95[1]), "pre_only_ahk": edge(f_pre_ahk, PLANCK95[1]),
           **{b: edge(lambda c, T=T: f_after(c, T), PLANCK95[1]) for b, T in BG.items()}},
    "68": {"pre_only": edge(f_pre, PLANCK68[1]), "pre_only_ahk": edge(f_pre_ahk, PLANCK68[1]),
           **{b: edge(lambda c, T=T: f_after(c, T), PLANCK68[1]) for b, T in BG.items()}},
}
for lvl in ("95", "68"):
    out["planck_edges"][lvl + "_r"] = {k: r_of(v) for k, v in out["planck_edges"][lvl].items()}

# (5) the three regions on the Quintin-type line (the paper's Table)
c95 = out["planck_edges"]["95"]["quintin"]
cfl = floors["quintin"]
out["regions_quintin"] = {
    "A_controlled_tensor_excluded": {"cs": [cfl, 1.0], "r": [r_of(cfl), 24.0]},
    "A1_also_fnl_excluded_95": {"cs": [cfl, c95]},
    "A2_fnl_allowed_tensor_excluded_95": {"cs": [c95, 1.0], "r_min": r_of(c95)},
    "B_no_controlled_prediction": {"cs": [0.0, cfl]},
    "tensor_viable_at_tree_level": {"cs": [0.0, cs_t]},
    "decades_tensor_edge_below_floor": math.log10(cfl / cs_t),
    "ratio_planck95_edge_over_tensor_edge": c95 / cs_t,
}

# (6) curvaton dilution of the intrinsic amplitude
w = (R_BK / 24) ** 2
out["curvaton"] = {"weight_at_r_bound": w, "diluted_intrinsic_fnl": -35 / 16 * w,
                   "r_needed_for_0p5": 24 * math.sqrt(0.5 / (35 / 16)),
                   "r_needed_for_0p5_at_minus1p25": 24 * math.sqrt(0.5 / 1.25)}

with open(os.path.join(HERE, "results.json"), "w") as fh:
    json.dump(out, fh, indent=2)
print(json.dumps(out, indent=2))

