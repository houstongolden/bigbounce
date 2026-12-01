#!/usr/bin/env python3
"""Exact-rational check of the four-vertex table printed in A3M v3M.1.0, Appendix A.

Pure standard library (fractions); no sympy needed.  Verifies, for the four source-level cubic-vertex
shape contributions of Cai et al. 2009 at epsilon = 3/2 (sums over ORDERED pairs / ORDERED distinct
triples, the convention of their vertex rows):
  * squeezed (k1 -> 0, k2 = k3), equilateral and folded f_NL = (10/3) A / sum k^3
    -> -35/16, -255/128, -9/8, per vertex and in total;
  * the collapsed degree-9 polynomial of Appendix A equals 256 Pi k^2 A identically (generic point);
  * Li et al. 2016 Eq. (4.19) at c_s = 1 equals the four-vertex sum identically (generic point);
  * the epsilon-order grouping (-5/2, +5/16, 0) of the squeezed amplitude.
Runtime < 1 s.
"""
import json, os
from fractions import Fraction as F
from itertools import permutations

HERE = os.path.dirname(os.path.abspath(__file__))
EPS = F(3, 2)


def sums(k):
    pair = lambda a, b: sum(k[i]**a * k[j]**b for i, j in permutations(range(3), 2))
    tri = lambda a, b, c: sum(k[i]**a * k[j]**b * k[l]**c for i, j, l in permutations(range(3), 3))
    return pair, tri


def rows(k, eps=EPS, split=False):
    P = (k[0] * k[1] * k[2])**2
    S3 = sum(x**3 for x in k)
    pair, tri = sums(k)
    redef_e1 = -eps / 2 * S3
    redef_e2 = -eps**2 / (32 * P) * (pair(7, 2) + pair(6, 3) - 2 * pair(5, 4) - 2 * tri(5, 2, 2) - tri(4, 3, 2))
    zzd_e2 = -eps**2 / 12 * S3
    zzd_e3 = eps**3 / 24 * S3
    cross = eps**2 / (24 * P) * (2 * pair(7, 2) - 2 * pair(5, 4) - tri(5, 2, 2))
    chi2 = eps**3 / (96 * P) * (sum(x**9 for x in k) - 3 * pair(7, 2) - pair(6, 3) + 3 * pair(5, 4)
                                - tri(5, 2, 2) + tri(4, 3, 2))
    if split:
        return {"e1": redef_e1, "e2": redef_e2 + zzd_e2 + cross, "e3": zzd_e3 + chi2}, S3
    return [redef_e1 + redef_e2, zzd_e2 + zzd_e3, cross, chi2], S3


def fnl(k):
    r, S3 = rows(k)
    return [F(10, 3) * x / S3 for x in r]


out = {}
# equilateral and folded are exact
eq = fnl([F(1)] * 3)
fo = fnl([F(2), F(1), F(1)])
assert sum(eq) == F(-255, 128) and sum(fo) == F(-9, 8)
assert eq == [F(-35, 32), F(-5, 32), F(-5, 8), F(-15, 128)]
out["equilateral"] = {"per_vertex": [str(x) for x in eq], "total": str(sum(eq))}
out["folded"] = {"per_vertex": [str(x) for x in fo], "total": str(sum(fo))}

# squeezed limit: exact rational evaluation at k1 = 10^-n; the remainder is O(k1^2)
target = [F(-25, 16), F(-5, 32), F(0), F(-15, 32)]
sq = {}
for n in (3, 6, 9):
    f = fnl([F(1, 10**n), F(1), F(1)])
    dev = [abs(a - b) for a, b in zip(f, target)]
    assert max(dev) < F(10, 10**(2 * n)), (n, dev)
    assert abs(sum(f) - F(-35, 16)) < F(10, 10**(2 * n))
    sq[f"k1=1e-{n}"] = {"total_minus_target": float(sum(f) - F(-35, 16))}
out["squeezed"] = {"per_vertex_limit": [str(x) for x in target], "total_limit": "-35/16", "convergence": sq}

# collapsed polynomial and Li Eq. (4.19) at c_s = 1, at generic rational points
for k in ([F(3), F(5), F(7)], [F(2, 3), F(11, 7), F(13, 5)]):
    r, S3 = rows(k)
    P = (k[0] * k[1] * k[2])**2
    pair, tri = sums(k)
    d522 = k[0]**5 * k[1]**2 * k[2]**2 + k[1]**5 * k[0]**2 * k[2]**2 + k[2]**5 * k[0]**2 * k[1]**2
    poly = (9 * sum(x**9 for x in k) + 3 * pair(7, 2) - 27 * pair(6, 3) + 15 * pair(5, 4)
            - 198 * d522 + 27 * tri(4, 3, 2))
    assert 256 * P * sum(r) == poly
    li = ((F(-105, 32) + F(39, 16) + F(9, 128)) * S3 + F(3, 256) * 9 * pair(2, 1)
          + F(3, 256) / P * (3 * sum(x**9 for x in k) + pair(7, 2) - 9 * pair(6, 3) + 5 * pair(5, 4)))
    assert li == sum(r)
out["collapsed_polynomial_identity"] = True
out["li_4.19_cs1_equals_vertex_sum"] = True

# epsilon-order grouping of the squeezed amplitude
g, S3 = rows([F(1, 10**9), F(1), F(1)], split=True)
grp = {key: F(10, 3) * v / S3 for key, v in g.items()}
assert abs(grp["e1"] - F(-5, 2)) < F(1, 10**15) and abs(grp["e2"] - F(5, 16)) < F(1, 10**15) and abs(grp["e3"]) < F(1, 10**15)
out["epsilon_order_squeezed"] = {"e1": "-5/2", "e2": "5/16", "e3": "0"}

# the uniform factor two: the printed amplitudes of Cai et al. vs the vertex-sum limits
printed = {"squeezed": F(-35, 8), "equilateral": F(-255, 64), "folded": F(-9, 4)}
mine = {"squeezed": F(-35, 16), "equilateral": sum(eq), "folded": sum(fo)}
out["printed_over_vertex_sum"] = {c: str(printed[c] / mine[c]) for c in printed}
assert set(out["printed_over_vertex_sum"].values()) == {"2"}

with open(os.path.join(HERE, "vertex_sum_check.json"), "w") as fh:
    json.dump(out, fh, indent=2)
print(json.dumps(out, indent=2))
print("ALL CHECKS PASS")
