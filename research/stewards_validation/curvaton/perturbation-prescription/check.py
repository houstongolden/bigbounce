"""Test tensor propagation under two prescribed gradient operators on matched metrics."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad,solve_ivp

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/"smooth-history"))
import solve as bg

Y=np.arcsinh(1.)


def calculate(row):
    half=row["width_y"]
    def w(y):
        return bg.W+(bg.WE-bg.W)*bg.step((y-bg.YS+half)/(2*half))*(1-bg.step((y+half)/(2*half)))
    def clock(y):
        return 2*np.cosh(y)/(3*(1+w(y))*bg.P)
    def rhs(y,la):
        return clock(y)*bg.P*np.tanh(y)/np.cosh(y)
    def background(points):
        parts=[]
        la=[0.]
        for lo,hi in zip(points,points[1:]):
            sol=solve_ivp(rhs,(lo,hi),la,rtol=2e-12,atol=2e-14,method="DOP853",dense_output=True)
            assert sol.success
            parts.append((min(lo,hi),max(lo,hi),sol.sol))
            la=sol.y[:,-1]
        return parts
    segments=background([0,-half,-Y,bg.YS+half,bg.YS-half,-40.])+background([0,half,Y,bg.YR])
    def a(y):
        for lo,hi,sol in segments:
            if lo-1e-13<=y<=hi+1e-13:
                return np.exp(sol(y)[0])
        raise ValueError(y)
    def om(y):
        return 1-2/np.cosh(y)**2
    def integ(fun,lo=-Y,hi=Y):
        cuts=sorted(set([lo,hi]+[l for l,_,_ in segments if lo<l<hi]))
        return sum(quad(fun,l,h,epsabs=1e-11,epsrel=1e-10)[0] for l,h in zip(cuts,cuts[1:]))
    optical=integ(lambda y:clock(y)/a(y)*np.sqrt(max(0.,-om(y))))
    duration=integ(clock)
    planck_k=3**.5*bg.P/np.sqrt(8*np.pi*row["rho_c_unreduced_planck4"])
    # Regular dimensionless flux p=a² h_eta/(Omega), eta in t_d/a_B.
    def transfer(k,deformed=True):
        mat=np.eye(2).ravel()
        for lo,hi in zip([-Y,-half,0,half],[-half,0,half,Y]):
            def eq(y,v):
                scale=a(y)
                jac=clock(y)/scale
                m=v.reshape(2,2)
                return (jac*np.array([(om(y) if deformed else 1)*m[1]/scale**2,
                                     -k*k*scale**2*m[0]])).ravel()
            s=solve_ivp(eq,(lo,hi),mat,method="DOP853",rtol=2e-10,atol=1e-12)
            assert s.success
            mat=s.y[:,-1]
        return mat.reshape(2,2)
    def midpoint(k,n):
        # Exact exponential for each frozen generator, positive eigenvalues ±lambda.
        state=np.array([1.,0.])
        dy=2*Y/n
        for j in range(n):
            y=-Y+(j+.5)*dy
            scale=a(y)
            A=clock(y)*om(y)/scale**3
            B=-clock(y)*k*k*scale
            arg=np.sqrt(A*B)*dy
            state=np.cosh(arg)*state+dy*np.sinh(arg)/arg*np.array([A*state[1],B*state[0]])
        return state[0]
    m0=transfer(0.)
    exact=integ(lambda y:clock(y)*om(y)/a(y)**3)
    np.testing.assert_allclose(m0,[[1.,exact],[0.,1.]],atol=1e-9)
    m=transfer(planck_k)
    np.testing.assert_allclose(np.linalg.det(m),1.,rtol=1e-8)
    mid=[midpoint(planck_k,n) for n in (1024,8192)]
    assert abs(mid[-1]/m[0,0]-1)<1e-6
    hi=[transfer(k)[0,0] for k in (50.,100.)]
    slope=np.log(hi[1]/hi[0])/50.
    assert abs(slope/optical-1)<.015
    # Growing incoming long-wave tensor, compared on the thermal surface, not at re-entry.
    deficit=integ(lambda y:2*clock(y)/(np.cosh(y)**2*a(y)**3),-40.,bg.YR)
    # Bound missing negative-y tail by its maximum 2 sech²(-40) times total I.
    ratio=1-deficit/row["mode_integral_to_thermal"]
    return dict(width=half,duration_td=duration,optical_length_td_over_aB=optical,
                planck_cutoff_kappa=planck_k,eikonal_exponent_at_cutoff=optical*planck_k,
                kappa_for_unit_exponent_in_planck_physical_units=1/(optical*planck_k),
                cutoff_deformed_constant_seed=m[0,0],cutoff_dressed_constant_seed=transfer(planck_k,False)[0,0],
                cutoff_deformed_matrix=m.tolist(),midpoint_relative_errors=[abs(val/m[0,0]-1) for val in mid],
                pivot_eikonal_parameter=row["thermal_kappa"]*optical,
                zero_mode_tensor_gain_vs_classical_at_thermal=ratio,
                missing_tail_bound_on_gain=2/np.cosh(40.)**2,
                formal_high_k_slope=slope)


if __name__=="__main__":
    prior=json.loads((ROOT.parent/"smooth-history/results.json").read_text())
    print(json.dumps([calculate(r) for r in prior["cases"]],indent=2))
