"""Check the grouped real-variable tensor source in exact arithmetic."""
from fractions import Fraction as F
from random import Random

rng = Random(20261210)
for _ in range(200):
    D, C, ell, K2, u, A, v, z_residual, p_residual, weight = (
        F(rng.randrange(1,90),rng.randrange(1,20)) for _ in range(10))
    delta = ell-D
    J = ell*delta+4*K2
    diff, energy = v*v-K2*A*A, v*v+K2*A*A
    zc = D*A*v/(8*C)
    pc = (-diff-delta*A*v)/(8*D*u)
    Z = z_residual+weight*zc
    P = p_residual+weight*pc
    ha, hxi = diff/4, -A*v/4
    lapse = (D*u*P+weight*(ha-ell*hxi))/C
    shift = u*P+(J/D+delta)*Z-ell*lapse+weight*hxi
    low_lapse = D*u*p_residual/C+weight*(D+ell)*A*v/(8*C)
    low_shift = (u*p_residual+(J/D+delta)*z_residual-ell*low_lapse
                 +weight*(u*pc+(ell*delta/D+delta)*zc-ell*diff/(8*C)+hxi))
    assert lapse == low_lapse+weight*diff/(8*C)
    assert shift == low_shift+weight*K2*A*v/(2*C)
    assert v*(lapse-2*Z)/2+A*shift/4 == weight*v*energy/(16*C)+v*(low_lapse-2*Z)/2+A*low_shift/4
    assert -3*K2*A*(2*Z+lapse)/2+3*v*shift/4 == weight*3*K2*A*energy/(16*C)-3*K2*A*(2*Z+low_lapse)/2+3*v*low_shift/4
print("200 exact-rational source identities passed")
