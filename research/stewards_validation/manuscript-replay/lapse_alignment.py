"""Directional lapse row from the unreduced metric, then a proper-time challenge."""
import sympy as sp
import numpy as np
from scipy.optimize import brentq
from math import exp,sqrt,radians,sin
import direction_adm as a

# The lapse component of the inverse joint block is t^T/C.
p,l,b,d,m=a.p,a.ell,a.b,a.d,a.m
t=sp.Matrix([a.D,d,0,1,a.D-(p+l-b),-2*m,0])
assert (a.M*t-a.C*sp.eye(7)[:,3]).applyfunc(sp.expand)==sp.zeros(7,1)
Q=sp.hessian(a.L+a.gradient,[a.z,a.c,a.u,a.v,a.w,a.a,a.x,a.r,a.t])[2:,:2]/2
H,S,z,q=sp.symbols('H S z q')
delta=3*S*z/2
on_shell={p:H-S+delta,l:H+2*S-2*delta,d:delta,m**2:9*S**2*z*(1-z),
          a.V:3*H**2-3*S**2-(1-a.g)*a.X-15*a.X**2-3*H*b,a.k**2:q}
row=(-t.T*Q).applyfunc(lambda x:sp.expand(x).subs(on_shell).expand())
D=H-S+delta-b/2
cross={H:b/2+S-delta}
expected=sp.Matrix([[-a.G*q-9*S**2+delta**2,delta*(delta-3*S)]])
assert (row.subs(cross)-expected).applyfunc(sp.expand)==sp.zeros(1,2)
assert row[0].diff(q)==-a.G
assert sp.expand(expected[0].subs({z:0,q:-9*S**2/a.G}))==0
# At z=0 time and angle derivatives of the zeta coefficient do not enter.
dt,Rt,Rz=sp.symbols('Ddot Rt Rz')
J=sp.Matrix([[row[0].diff(q),Rt,Rz],[0,dt,D.diff(z)],[0,0,delta.diff(z)]])
assert sp.expand(J.det()+a.G*dt*3*S/2)==0
print('Raw ADM row, full position response at D=0 and transverse Jacobian passed.')

from proper_replay import right,end,seed,gamma,profiles,matrix,background,Hin,Nin,Sin

def solve(time,z,q,model):
    phi,y,H,N,_=right(time)
    shear=seed*exp(-3*N)
    X=y*y/2
    b=gamma*y**3
    g,_,V,_=profiles(phi)
    d=1.5*shear*z
    p=H-shear+d
    ell=3*H-2*p
    m=-3*shear*sqrt(z*(1-z))
    f2,f3=(0.,2e6) if model=='cubic' else (300.,6e5)
    F=1+f2*X**2+f3*X**3
    G=1-3*f2*X**2-5*f3*X**3
    C=X*(1-g+30*X)+3*H*b+.75*b*b
    A=matrix(ell,p,d,m,b,X,g,V,F,G,sqrt(q))
    source=np.column_stack((-A[2:,:2],np.eye(5,2)))
    response=np.linalg.solve(A[2:,2:],source)[2]
    return C*response, shear, G, p-b/2, C

def crossing(z):
    return brentq(lambda t:solve(t,z,0.,'cubic')[3],0,end,xtol=1e-17)

for model in ('cubic','mixed'):
    t0=crossing(0)
    _,s,G,_,C=solve(t0,0,0,model)
    q0=-9*s*s/G
    phi,y,H,N,L=right(t0)
    ratio=sqrt(q0)*exp(N+2*L-Nin-2*Sin)/abs(Hin)
    ref=.1809633989900951 if model=='cubic' else .7396152362042521
    assert abs(ratio/ref-1)<1e-6
    # Locate the zero directly from the metric solver, without imposing q0.
    qr=brentq(lambda q:solve(t0,0,q,model)[0][0],0.,1e-9,xtol=1e-23)
    print(model,'proper time, field, ratio, predicted and direct q',t0,phi,ratio,q0,qr)
    assert abs(qr/q0-1)<.001
    _,dy,dh,_,_=background(t0,right(t0))
    slope=dh+3*H*s-1.5*gamma*y*y*dy
    for h in (1e-4,1e-5,1e-6):
        deriv=(solve(t0+h,0,q0,model)[0][2]-solve(t0-h,0,q0,model)[0][2])/(2*h)
        print('time offset, numerical and predicted slope',h,deriv,slope)
        assert abs(deriv/slope-1)<1e-5
    print('angle, crossing time, G, C times lapse response to w, delta')
    for angle in (0,.1,1,2,10,45,90):
        z=sin(radians(angle))**2
        time=crossing(z)
        row,s,G,D,C=solve(time,z,q0,model)
        d=1.5*s*z
        print(angle,time,G,row[3],d)
        np.testing.assert_allclose(row,[-G*q0-9*s*s+d*d,d*(d-3*s),0,d],
                                   rtol=1e-7,atol=1e-16)
        if angle:
            assert row[3]>0
print('PASS')
