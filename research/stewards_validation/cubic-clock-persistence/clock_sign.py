"""Test signs with an explicit positive perturbation of the lapse."""
import sympy as sp

e,alpha,y,dy,T,Z,X = sp.symbols('e alpha y dy T Z X',nonzero=True)
N = 1+e*alpha


def linear(expr):
    return sp.factor(expr.diff(e).subs(e,0))


# The tensor kinetic momentum carries the factor exp(2 zeta)/N.
# Inverting it agrees with c2 = alpha2 - 2 Z in the pinned manuscript.
assert linear(N/sp.exp(2*e*Z)) == alpha-2*Z
F = 1+2000000*X**3
assert sp.expand(linear(N*F.subs(X,X/N**2))-alpha*(1-10000000*X**3)) == 0
# dy denotes dy/dphi. Evaluating on the displaced graph contributes y*dy*T.
kinetic = (y+e*T*y*dy)**2/(2*N**2)
assert sp.factor(linear(kinetic)-y**2*(T*dy-alpha)) == 0
assert linear(kinetic).subs(T,alpha/dy) == 0
assert sp.factor(linear(kinetic).subs(T,-alpha/dy)) == -2*alpha*y**2
print('PASS positive lapse convention, kinetic graph shift +alpha/(dy/dphi)')
