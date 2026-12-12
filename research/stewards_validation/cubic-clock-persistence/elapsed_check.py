"""Check weighted closure, invertibility of the probes and extra trajectories."""
import sympy as sp
from elapsed import R, background, column, matrix, points

if not __debug__:
    raise RuntimeError('Run with assertions')

A,v,Z,u,a,p,h = variables = sp.symbols('A v Z u a p h')
H,D,B,C,d,K,F,G = sp.symbols('H D B C d K F G')
basis = [A**3,A*A*v,A*v*v,v**3,A*Z,A*u,v*Z,v*u,a,p,A*h,v*h]
powers = {sp.Poly(term,*variables).monoms()[0] for term in basis}
lapse = (D*u-((B-D)*d+4*G*K)*Z+(v*v-G*K*A*A+(B-D)*v*A)/4)/C
zd = d*Z+D*lapse-v*A/4
shift = u+zd-B*lapse
rates = [v,-3*H*v-F*K*A,zd,
         4*K*(F*Z+G*lapse)-d*shift+(v*v+F*K*A*A)/2-3*H*u,
         p+v*(lapse-2*Z)/2+shift*A/4,
         -3*(2*F*Z+G*lapse)*K*A/2+3*shift*v/4-3*H*p-9*F*K*a,
         -lapse]
observable = 9*a+2*A*Z+h*(9*v/2-(H/4+13*d/6)*A)
for term in basis:
    derivative = sum(term.diff(x)*f for x,f in zip(variables,rates,strict=True))
    assert set(sp.Poly(derivative,*variables).monoms()) <= powers
assert set(sp.Poly(observable,*variables).monoms()) <= powers


def evaluate(data):
    return [int(term.subs(dict(zip(variables,data,strict=True)))) for term in basis]


P = sp.Matrix([evaluate(data) for data in points])
assert P.det() != 0
print('probe determinant', P.det())
k = R('8.906660565627987e-6')
for seed in ('0','1.7725099365127051e-6','1e-5'):
    bg = background(R(seed),k)
    M = matrix(R(seed),k)
    for data in [(2,-1,3,2,-2,1,5),(-1,3,1,-2,3,7,-1),(0,0,1,-1,0,0,2)]:
        weights = sp.Matrix([evaluate(data)])*P.inv()
        coeff = [R(int(w.p))/int(w.q) for w in weights]
        for j,value in enumerate(column(bg,data)):
            assert value.overlaps(sum(coeff[i]*M[i,j] for i in range(12)))
print('PASS: closure and 108 coefficient comparisons')
