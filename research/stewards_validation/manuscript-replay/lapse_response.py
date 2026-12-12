"""Exact reconstruction and a numerical challenge from the original probe matrix."""
from finite_gain import src,sol,axis,entry,exit_,unit
from scipy.optimize import brentq
import math
import numpy as np
import sympy as sp

p,l,b,q,C,G,Z,E,U=sp.symbols('p ell b q C G zeta E u')
D=p-b/2
d=l-p
B=p+l-b
J=(B-D)*d+G*q
a=(D*U-J*Z)/C
rate=d*Z+D*a
xi=U+rate-B*a
trace=2*rate-xi-(2*p+l)*a
L=1+3*b*D/(2*C)
assert sp.cancel(sp.diff(trace,U)+L)==0
u=sp.solve(trace-E,U)[0]
assert sp.cancel(L*u-(d+3*b*J/(2*C))*Z+E)==0
assert sp.cancel(C*L*a.subs(U,u)+(d*d+G*q)*Z+D*E)==0
assert sp.cancel(a.subs(q,-d*d/G).subs(p,b/2))==0
assert sp.cancel(a.subs(p,b/2).diff(q)+G*Z/C)==0
print('Exact lapse inverse and response slope verified.')

cross=brentq(lambda phi:sol(phi)[0]-sol(phi)[2]-.0015*sol(phi)[1]**3,entry,exit_,xtol=1e-18)
st=sol(cross)
H,y,s=st[:3]
q1=src.directions(sol,axis,entry,1.,0.)(cross)[1]
print('crossing field, Delta, q at unit entry ratio',cross,3*s,q1)
for model in ('x3','mixed'):
    poly=src.COEFFICIENTS[model]
    D,C,_,_=src.principal(cross,st,np.array([0.,0.,1.]),poly)
    G=src.material(cross,y,poly)[4]
    target=-9*s*s/G
    assert G<0 and 1e-12<target<1e-9
    ratio=math.sqrt(target/q1)
    print(model,'G, q*, entry ratio',G,target,ratio)
    X=y*y/2
    b=.003*y**3
    a0=3*s*(1+1.5*b*(D+3*s)/C)
    a1=1.5*b*G/C
    L=1+1.5*b*D/C
    print('momentum crossover q and entry ratio',abs(a0/a1),math.sqrt(abs(a0/a1)/q1))
    print('entry ratio, |du/dR|, |du/dE|, |dalpha/dR|')
    for rho in (.05,.1,.25,.5):
        q=rho**2*q1
        print(rho,abs((a0/q+a1)/(4*L)),1/abs(L),abs((9*s*s/q+G)/(4*C*L)))
        assert abs(a0)>abs(a1*q)
    print('q/q*, raw lapse row in zeta and normalized momentum, predicted zeta slope')
    for scale in (.5,1.,2.):
        wave=src.directions(sol,axis,entry,ratio*math.sqrt(scale),0.)
        _,aux=src.system(cross,sol,wave,poly,unit)
        raw=aux[0,[0,3]]
        predicted=-9*s*s*(1-scale)/C
        print(scale,*raw,predicted)
        # Probe extraction loses precision in tiny mixed terms.
        assert abs(raw[0]-predicted)<1e-10 and abs(raw[1])<1e-12
        if scale!=1:
            assert raw[0]*predicted>0
