"""Field-clock challenge to the instantaneous kernel in the even sector."""
from finite_gain import src,sol,axis,entry,exit_,unit,poly,even
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
import numpy as np
import math
import sympy as sp

D,d,C=sp.symbols('D d C',real=True)
V=sp.Matrix([[D**2,D*d],[D*d,C+d*d]])/C
assert sp.cancel(V.det()-D**2/C)==0
assert sp.cancel((V.det()/D**2/V.trace()).subs(D,0)-1/(C+d*d))==0
assert V.subs(D,0)*sp.Matrix([1,0])==sp.zeros(2,1)
print('Velocity determinant and small eigenvalue coefficient passed.')

def check(deg,ratio):
    wave=src.directions(sol,axis,entry,ratio,math.radians(deg))
    def data(phi):
        state=sol(phi)
        n,_=wave(phi)
        return src.principal(phi,state,n,poly)[:2]
    cross=brentq(lambda phi:data(phi)[0],entry,exit_,xtol=1e-18)
    H,y,s,t,N=sol(cross)
    z=wave(cross)[0][0]**2
    d=1.5*s*z
    dh,dy,ds=src.rhs(cross,H,y,s)
    Ddot=dh+(-1+1.5*z)*ds+9*s*s*z*(1-z)-.0045*y*y*dy
    D,C=data(cross)
    assert abs(D)<1e-17 and Ddot>0 and C>0
    da=(Ddot+d*d)/C
    ddchi=d*(1+da)
    dddz=2*Ddot*da-d*ddchi
    def matrices(phi):
        M,B=src.system(phi,sol,wave,poly,unit)
        return M[np.ix_(even,even)],B[:,even]
    M,B=matrices(cross)
    initial=np.array([0.,0.,math.exp(3*N)/unit,0.])
    assert np.max(abs(y*(M@initial)[:2]))<1e-10
    np.testing.assert_allclose((B@initial)[:2],[0.,1.],atol=1e-9,rtol=1e-9)
    # Symmetric differences from the full linear system, not its reduced jets.
    def sample(dt):
        stop=brentq(lambda phi:sol(phi)[3]-t-dt,entry,exit_,xtol=1e-18)
        out=solve_ivp(lambda phi,x:matrices(phi)[0]@x,(cross,stop),initial,
                      method='DOP853',rtol=1e-12,atol=1e-17,first_step=abs(stop-cross)/4)
        assert out.success
        M,B=matrices(stop)
        x=out.y[:,-1]
        return np.r_[sol(stop)[1]*(M@x)[:2],(B@x)[0]]
    def jets(h):
        plus,minus=sample(h),sample(-h)
        return np.array([(plus[2]-minus[2])/(2*h),(plus[1]-minus[1])/(2*h),
                         (plus[0]+minus[0]-2*y*(M@initial)[0])/h**2])
    coarse,fine=jets(.004),jets(.002)
    est=(4*fine-coarse)/3
    ref=np.array([da,ddchi,dddz])
    print(deg,ratio,'%.9g'%cross,*('%.10g'%x for x in ref),
          *('%.10g'%x for x in est),flush=True)
    np.testing.assert_allclose(est,ref,rtol=1e-4,atol=1e-14)

print('degrees ratio phi_cross alpha_dot chi_ddot zeta_3 then three estimates')
for angle in [0,45,90]:
    for ratio in [.05,5,500]:
        check(angle,ratio)
