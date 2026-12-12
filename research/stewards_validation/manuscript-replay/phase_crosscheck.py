"""Eliminate the momentum symbolically, then integrate the principal term."""
import sympy as sy
from math import exp, sqrt
from scipy.optimize import brentq
from scipy.integrate import quad
from proper_replay import background, left, right, start, end, seed, profiles

H,s,D,C,F,G,q,z,zd,zdd,Dd,Cd,Gd = sy.symbols("H s D C F G q z zd zdd Dd Cd Gd")
d = 3*s
ell = H+2*s
a = (zd-d*z)/D
u = (C*a+(d*(D+d)+G*q)*z)/D
xi = u+zd-(2*D+d)*a
ud = sum(sy.diff(u,x)*rate for x,rate in
         [(q,-2*ell*q),(s,-3*H*s),(D,Dd),(C,Cd),(G,Gd),(z,zd),(zd,zdd)])
eq = sy.cancel((ud+3*H*u-F*q*z-G*q*a+d*xi)*D**2/C)
assert sy.diff(eq,zdd)==1
assert sy.simplify(sy.diff(eq,q)-z*(D*(ell*G+Gd-F*D)-G*Dd)/C)==0
assert sy.simplify(sy.diff(eq,q).subs(Gd,0)-sy.diff(eq,q))!=0
print("unit acceleration and principal coefficient verified, missing G derivative detected")

def sample(t,mixed):
    state = (left if t<0 else right)(t)
    phi,y,H,N,S = state
    _,dy,dh,_,_ = background(t,state)
    X = y*y/2
    s = seed*exp(-3*N)
    C = X*(1-profiles(phi)[0]+30*X+.018*H*y+.000054*X**2)
    D = H-s-.0015*y**3
    Dd = dh+3*H*s-.0045*y*y*dy
    a,b = (300,600000) if mixed else (0,2000000)
    F = 1+a*X**2+b*X**3
    G = F-2*X*(2*a*X+3*b*X**2)
    Gd = -(6*a*X+15*b*X**2)*y*dy
    cs = sqrt(((Gd+(H+2*s)*G-F*D)*D-G*Dd)/C)
    return D, G, s, exp(N+2*S), cs

for mixed in (False, True):
    t0 = brentq(lambda t:sample(t,mixed)[0],0,end,xtol=1e-17)
    _,G,s,A,_ = sample(t0,mixed)
    k = 3*s*A/sqrt(-G)
    def rate(t):
        *_,scale,speed = sample(t,mixed)
        return speed*k/scale
    result,err = quad(rate,start,end,points=[0,t0],epsabs=1e-15,limit=300)
    print("mixed" if mixed else "cubic", "phase",result,"estimated integration error",err)
    assert (1.4e-5<result<1.8e-5) if mixed else (7e-6<result<8.1e-6)
