"""Check the regular energy and the short-time obstruction in a fixed norm."""
import sympy as s
from math import exp, sqrt, pi, hypot
from scipy.integrate import solve_ivp
from proper_replay import start, left

F,Ft,k,ell,mu,q,w,M,H=s.symbols('F Ft k ell mu q w M H',real=True)
E=(F*k**2+mu**2)*q**2+w**2
change=E.diff(q)*w-E.diff(w)*(3*H*w+(F*k*k+M)*q)+E.diff(F)*Ft-E.diff(k)*ell*k
expected=(Ft-2*ell*F)*k**2*q**2-6*H*w**2+2*(mu**2-M)*q*w
assert s.expand(change-expected)==0
assert s.expand(change-expected.subs(M,0))!=0
print('Unshifted rate identity passed. Missing mass term detected.')
_,yi,_,Ni,Si=left(start)
Fi=1+2e6*(yi*yi/2)**3
tau_end=pi/(2*sqrt(Fi))
scale=.01
print('initial k, negative normalized derivative, fixed gain, regular gain')
for ki in (10,100,1000,10000):
    # Perpendicular wave. Only the time coordinate is rescaled.
    def data(tau):
        _,y,H,N,S=left(start+tau/ki)
        shear=1.7725099365127051e-6*exp(-3*N)
        return H,1+2e6*(y*y/2)**3,exp(Ni-Si-N+S),-9*shear**2
    def rhs(tau,x):
        H,F,K,M=data(tau)
        return x[1],-3*H*x[1]/ki-(F*K*K+M/ki**2)*x[0]
    assert start+tau_end/ki<0
    out=solve_ivp(rhs,(0,tau_end),[1,0],method='DOP853',rtol=1e-12,atol=1e-14)
    assert out.success
    q,w=out.y[:,-1]
    _,F,K,_=data(tau_end)
    fixed=hypot(scale*q,ki*w)/scale
    regular=hypot(hypot(scale,ki*K*sqrt(F))*q,ki*w)/hypot(scale,ki*sqrt(Fi))
    print(ki,-w/sqrt(Fi),fixed,regular)
    assert fixed>0.9*ki*sqrt(Fi)/scale and .52<regular<1.92
assert abs(-w/sqrt(Fi)-1)<.001
