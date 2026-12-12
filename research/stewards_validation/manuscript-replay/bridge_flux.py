"""Check scalar transfer up to the interior handoff via the eliminated equation."""
from bridge_scalar import b,src,line,early,cut,end,safe_switch,transfer,unit
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from math import exp,sqrt
import numpy as np

fixed=1.7725099365127051e-6
ns=dict(vars(b),fixed=fixed)
exec(src.replace(line,"seed = fixed"),ns)
seed,ext,interior,anchor=ns["legs"]("DOP853")

for width in (.005,.01,.015,.02):
    l,r=b.RESCALED_CUT-width,b.RESCALED_CUT+width
    bg,_=b.make_bridge(seed,ext,interior,l,r,"DOP853",switch_profile=safe_switch)
    axis=b.axial_log_scale(bg,anchor(r),r,early,end,"DOP853")
    star=brentq(lambda t:bg(t)['D'],0,.01)
    k=3*bg(star)['shear']*exp(anchor(star))/sqrt(-bg(star)['G'])
    def offset(t):
        w=bg(t)
        D,d=w['D'],3*w['shear']
        J=d*(D+d)+w['G']*(k*exp(-axis(t)))**2
        return exp(3*w['alpha'])*J/(D*unit)
    def flux(t,x):
        w=bg(t)
        D,C,H,d=w['D'],w['scalar_kinetic'],w['H'],3*w['shear']
        assert D<0 and C>0
        V=exp(3*w['alpha'])
        q=(k*exp(-axis(t)))**2
        Ddot=w['dH']-w['ds']-w['db']/2
        mass=d*d*(3+(2*d-3*H)/D-Ddot/D**2)
        force=mass+q*w['scalar_gradient']/D**2
        z,L=x[:2],x[2:]
        return np.r_[d*z+unit*D*D/(V*C)*L,-d*L-V/unit*force*z]/w['y']

    path=[early,cut,l,r]
    regular=transfer(bg,axis,k,path,"DOP853",False)[0]
    v=np.array([1.,0.,-offset(early),1.])
    for lo,hi in zip(path,path[1:]):
        sol=solve_ivp(flux,(lo,hi),v,method="DOP853",rtol=2e-11,atol=1e-14)
        assert sol.success
        v=sol.y[:,-1]
    v[2:]+=offset(r)*v[:2]
    M=v.reshape(2,2)
    print("width",width,"flux matrix",*M.flat,"det",np.linalg.det(M),
          "worst relative error",np.max(abs(M/regular-1)),flush=True)
    np.testing.assert_allclose(regular,M,rtol=1e-6,atol=1e-10)
    assert abs(np.linalg.det(M)-1)<1e-6
