"""Independent symbolic variation at H=0 and numerical cross-check of the pinned code."""
from fractions import Fraction as Q
import math
from pathlib import Path
import sys
import sympy as sp

if not __debug__:
    raise RuntimeError('Run with assertions enabled')
N,H,s,y,g,V,beta,gamma,gp,Vp,dh,dy = sp.symbols('N H s y g V beta gamma gp Vp dh dy')
X = y**2/2
G = 1-g
L = -3*(H**2-s**2)/N + G*X/N + beta*X**2/N**3 - N*V + gamma*H*y**3/N**3
# Divide out the volume before evaluating at H=0. Its time derivative then vanishes.
def dt(z):
    return z.diff(H)*dh+z.diff(y)*dy+z.diff(g)*gp*y+z.diff(V)*Vp*y

def at_zero(z):
    return sp.expand(z.subs({N:1,H:0}))

R = G*X+beta*X**2-V+3*s**2
K = G+6*beta*X
B = Vp-gp*X
constraint = at_zero(-L.diff(N))
volume = at_zero((3*L-dt(L.diff(H)))/3)
scalar = at_zero(dt(L.diff(y))+L.diff(g)*(-gp)-L.diff(V)*Vp)
assert sp.expand(constraint-(G*X+3*beta*X**2+V+3*s**2))==0
assert sp.expand(volume-(2*dh-gamma*y**2*dy+R))==0
assert sp.expand(scalar-(3*gamma*y**2*dh+K*dy+B))==0
solution = sp.solve([volume,scalar],[dh,dy],dict=True)[0]
assert sp.cancel(solution[dh]+(K*R+gamma*y**2*B)/(2*K+3*gamma**2*y**4))==0
assert 200*Q(22,10)**2 < 32**2 and 20*100**2 < 448**2
loss = Q(3,1000)*2*Q(2,10**8)*(448+32)
assert loss==Q(576,10**10) and loss<1
print('Variation and elimination passed. Exact fractional loss bound',loss)

code = Path(sys.argv[1]).resolve()/'frozen/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/papers/cubic-boundary-response/code'
sys.path.insert(0,str(code))
from axial_dhost import matter,rhs,density

cases = 0
for i in range(-160,161):
    phi = i/1000
    g,gp,V,Vp = matter(phi,-1)
    W = -V
    assert 0<W<=2e-8 and g<0 and abs(gp)<32 and abs(Vp)<=448*W
    for fraction in (0.,.25,.75,1.):
        delta = (1-fraction)*W
        X = 2*delta/(1-g+math.sqrt((1-g)**2+60*delta))
        for direction in (-1,1):
            y = direction*math.sqrt(2*X)
            s = math.sqrt(fraction*W/3)
            assert abs(density(phi,0,y)-2*g*X+3*s*s)<1e-12*W
            R = (1-g)*X+5*X**2+W+3*s*s
            K = 1-g+30*X
            pred = -(K*R+.003*y*y*(Vp-gp*X))/(2*K+3*.003**2*y**4)
            actual = rhs(phi,0,y,s,-1)[0]
            assert actual<0 and math.isclose(pred,actual,rel_tol=1e-13)
            cases += 1
print('Negative-profile checks against the frozen RHS',cases)
for sign in (-1,1):
    g,_,V,_ = matter(0,sign)
    y = math.sqrt(4*(-V)/(1-g+math.sqrt((1-g)**2-60*V))) if sign<0 else math.sqrt((g-1+math.sqrt((1-g)**2-60*V))/15)
    print('Isotropic origin',sign,y,rhs(0,0,y,0,sign)[0])
