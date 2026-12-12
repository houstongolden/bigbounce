"""Field-slice geometry through epsilon^5, with unknown amplitudes retained."""
from pathlib import Path
import sympy as sp
from two_check import solve_ivp,augmented,d

if not __debug__:
    raise RuntimeError('Assertions required')
A,Z,a1,a3,b1,b3,b5,W2,W4,e,u = sp.symbols('A Z a1 a3 b1 b3 b5 W2 W4 e u',real=True)
c = lambda n: sp.cos(n*u)
t = e*A*c(1)+e**3*(a1*c(1)+a3*c(3))+e**5*(b1*c(1)+b3*c(3)+b5*c(5))
z = e**2*Z*c(2)+e**4*(W2*c(2)+W4*c(4))
ricci = -t.diff(u,2)-2*z.diff(u)*t.diff(u)
wave = sp.expand(ricci.rewrite(sp.exp))
third = sum(wave.coeff(sp.exp(sign*3*sp.I*u)) for sign in (-1,1))
assert sp.expand(third.coeff(e,3)-9*a3-2*A*Z)==0
assert sp.expand(third.coeff(e,5)-9*b3-2*Z*a1-2*A*W2+4*A*W4)==0
print('orders 3 and 5',third.coeff(e,3),third.coeff(e,5),flush=True)

line = next(r for r in Path('two-output.txt').read_text().splitlines() if r.startswith('decimal witness '))
inputs = list(map(float,line.split()[2:]))
for name,values in [('paper',[0]*4),('joint',inputs)]:
    state = [0.8192279148168076,-0.46656965309535636]+[0.]*13
    state[6:8],state[12:14] = values[:2],values[2:]
    checks = []
    for method in ('DOP853','Radau'):
        ans = solve_ivp(augmented,(d['early_phi'],d['exit_phi']),state,method=method,
                        rtol=1e-11,atol=1e-16,t_eval=[0,d['exit_phi']])
        assert ans.success
        terms = []
        for label,x in zip(('bounce','exit'),ans.y.T,strict=True):
            fundamental = x[8]+x[10]
            piece = 2*x[6]*fundamental
            terms.append(piece)
            print(name,method,label,'Z %.12g a1 %.12g piece %.12g' % (x[6],fundamental,piece),end='')
            if name=='joint':
                print(' comparison epsilon %.8g' % ((8.9052e-14/abs(piece))**0.5))
            else:
                print()
        checks.append(terms)
    assert all(abs(a-b)<1e-7*abs(a) for a,b in zip(*checks,strict=True))
