"""Floating point cross-check from the pinned unmodified #44 two-column solver."""
import hashlib
import sys
from pathlib import Path
from math import exp, sqrt
import json
import numpy as np
from scipy.optimize import brentq

if not __debug__:
    raise RuntimeError('Run with assertions')
code = Path(__file__).resolve().parents[3]/'papers/axial-constraint-transfer/code'
for filename, expected in (
    ('regular_axial.py', '3ad101400fe12e91538c76a1d430c73260d44b2395bf85d0dab4dc70da8f7b82'),
    ('axial_dhost.py', '1ccd885e6f12fb6a1bd2c2868a3142ed2a01668903d6ee144443fdef6ba967bd')
):
    if hashlib.sha256((code/filename).read_bytes()).hexdigest() != expected:
        raise ValueError(filename)
sys.path.insert(0, str(code))
from regular_axial import background, transfer, matter, BETA, GAMMA, COEFFICIENTS

left, right = [brentq(lambda t:matter(t)[0]-1, a, b, xtol=1.e-16)
               for a, b in ((-.1, 0), (0, .15))]
seed = 1.7725099365127051e-6
sol, axis = background(seed, 5.e-13)
H0, _, _, _, lv0 = sol(left)


def expansion(t, r, poly):
    # Direct ADM trace with both inputs. No ratio evolution or endpoint shear.
    H, y, s, _, lv = sol(t)
    p, longitudinal = H-s, H+2*s
    b, X = GAMMA*y**3, y**2/2
    D, B = p-b/2, p+longitudinal-b
    sigma = X*(1-matter(t)[0]+6*BETA*X)-p*p-2*p*longitudinal+6*H*b
    q = (r*H0*exp(axis(left)-axis(t)))**2
    G = 1-3*poly[0]*X**2-5*poly[1]*X**3
    z, m = np.eye(2)
    u = m*abs(H0)*exp(3*(lv0-lv))
    lapse = (D*u-((B-D)*3*s+G*q)*z)/(sigma+2*B*D-D*D)
    velocity = 3*s*z+D*lapse
    shift = u+velocity-B*lapse
    return 2*velocity-shift-3*H*lapse


def rows(r, poly):
    T = np.array(transfer(sol, axis, left, right, r, poly, 5.e-13)['regular_transfer_matrix'])
    before, after = expansion(left, r, poly), expansion(right, r, poly)
    output = after@T
    # 2 n {delta K_out, delta K_in} / (partial_m K_out partial_m K_in)
    response = np.linalg.det(np.array([output, before]))/(after[1]*before[1])
    return float(response), before, output, T


brackets = [('mixed', .45599845, .45599847), ('x3', .38233439, .38233441)]


def check(name, lo, hi):
    poly = COEFFICIENTS[name]
    f = lambda r: rows(r, poly)[0]
    edges = [f(lo), f(hi)]
    assert edges[0] < 0 < edges[1]
    root = brentq(f, lo, hi, xtol=1.e-13)
    response, u, v, T = rows(root, poly)
    gain = v[1]/u[1]
    error = np.linalg.norm(v-gain*u)/np.linalg.norm(v)
    assert abs(response)<1.e-14 and error<1.e-13
    # Positive covariances with very different orientations, plus a nonzero
    # mixed curvature-expansion bracket at the expansion bracket zero.
    ratios = []
    for covariance in (np.eye(2), np.diag([1.e-2, 100]), np.array([[5.,2.],[2.,1.]])):
        ratios.append(float((v@covariance@v)/(u@covariance@u)))
    assert max(abs(y-gain**2) for y in ratios)<1.e-12
    assert abs(v[1]) > 1.e-5
    # Change half-momentum conventions at each end, carrying the rows along.
    Si = np.array([[1., 0.],[.013, 1.]])
    So = np.array([[1., 0.],[-.021, 1.]])
    transformed = So@T@np.linalg.inv(Si)
    exit_row = expansion(right, root, poly)@np.linalg.inv(So)
    moved = np.stack([exit_row@transformed, u@np.linalg.inv(Si)])
    wrong = np.stack([expansion(right, root, poly)@transformed, u])
    assert abs(np.linalg.det(wrong)) > 1.e-12
    assert abs(np.linalg.det(moved)) < 1.e-23
    print(json.dumps(dict(model=name, root=root, signs=edges, gain=float(gain),
                          relative_row_error=float(error), power_ratios=ratios,
                          outgoing_row=v.tolist(), incoming_row=u.tolist(),
                          controls=[f(.1), f(.8)]), allow_nan=False))


if __name__ == '__main__':
    for args in brackets:
        check(*args)
