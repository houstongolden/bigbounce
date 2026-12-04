"""Effective piecewise barotropic benchmark with a canonical spectator."""
import json
from math import asinh, cosh, exp, log, pi, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
from scipy.special import hankel1, h1vp

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"quasi-dust"))
import thermal_pivot as th

P, W, NU, J, C = th.P,th.W,th.NU,th.J,th.C
XR=1000.


def integral(p,low,high):
    return quad(lambda y:exp((1-3*p)*np.logaddexp(y,-y)-(1-3*p)*log(2)),
                low,high,epsabs=1e-13,epsrel=1e-11)[0]


def geometry(f,we):
    pe=2/(3*(1+we))
    ys=asinh(sqrt(1/f-1))
    ad=f**((P-pe)/2)
    ratio=pe/P
    early=integral(P,ys,np.inf)/ad**3
    stiff=ratio*integral(pe,0,ys)
    expanded=integral(P,0,asinh(XR))
    return pe,ys,ad,ratio,early+stiff+expanded


def run_case(f,we):
    pe,ys,ad,ratio,i_pre=geometry(f,we)
    def get(d):
        row=th.state(XR,d)
        irad=J*row["transfer_relative_to_infinite_dust_family"]-J/2-integral(P,0,asinh(XR))
        power=(th.NS_DERIV*C*(row["kappa"]/ad)**(1.5-NU)*ad**3*
               (i_pre+irad)/J/(th.M*row["tB_GeV_inverse"]))**2
        return row,power
    root=brentq(lambda d:log(get(d)[1]/th.AS),log(1e-16),log(100.),xtol=2e-13)
    state,power=get(root)
    k=state["kappa"]
    # Incoming dust asymptote at preparation k/(a |H|)=100. At these times
    # the neglected x^-2 correction underflows relative to floating-point unity.
    lnxi=log(100*P*ad/k)/(1-P)
    ne=P*lnxi+log(ad)+pe/2*log(f)
    umax=.01*exp(-3*(1-W)*ne)
    nstiff=-pe/2*log(f)
    return dict(f=f,we=we,rho_unreduced=exp(root),kappa=k,As=power,
                rms_sigma_M=sqrt(power)/th.NS_DERIV,preparation_to_switch_efolds=ne,
                stiff_efolds=nstiff,shear_bounce_over_switch=exp(-3*(we-1)*nstiff),
                initial_shear_for_one_percent_at_switch=umax,
                k_over_a_absH_at_switch=k/(f**(-pe/2)*P*sqrt(f*(1-f))),
                impulse_integral_to_thermal=i_pre, incoming_a_normalization=ad,
                post_osc_velocity_over_mfield=state["post_osc_residual_momentum_per_efold_relative"]*
                (J*state["transfer_relative_to_infinite_dust_family"])/
                (i_pre+J*state["transfer_relative_to_infinite_dust_family"]-J/2-integral(P,0,asinh(XR))))


def finite(f,we,k,tol=2e-11,start=-1e7):
    pe,ys,ad,ratio,i_pre=geometry(f,we)
    t=-start
    tau=t**(1-P)/((1-P)*ad)
    a=ad*t**P
    v=sqrt(pi*tau)/2*hankel1(NU,k*tau)
    veta=-v/(2*tau)-sqrt(pi*tau)/2*k*h1vp(NU,k*tau)
    u=v/a
    ud=veta/a**2-P/start*u
    def leg(p,tb,a0,y0,y1,u,ud):
        def rhs(y,s):
            return s[1],-(3*p-1)*np.tanh(y)*s[1]-(k*tb/a0)**2*cosh(y)**(2-2*p)*s[0]
        sol=solve_ivp(rhs,(y0,y1),[u,ud*tb*cosh(y0)],method="DOP853",rtol=tol,atol=tol*1e-3)
        assert sol.success
        u,uy=sol.y[:,-1]
        return u,uy/(tb*cosh(y1))
    u,ud=leg(P,1.,ad,asinh(start),-ys,u,ud)
    u,ud=leg(pe,ratio,1.,-ys,0.,u,ud)
    u,ud=leg(P,1.,1.,0.,asinh(XR),u,ud)
    amp=k**1.5*abs(u)/(sqrt(2)*pi)
    expected=C*(k/ad)**(1.5-NU)*ad**3*i_pre/J
    return amp/expected


def main():
    passive=run_case(.01,W)
    assert abs(passive['rho_unreduced']/5.8927e-14-1)<1e-5
    cases=[run_case(f,3.) for f in (.01,1e-6,1e-12)]
    modes={str(k):finite(.01,3,k) for k in (.003,.001,.0003)}
    assert abs(modes['0.0003']-1)<.0001
    tighter=finite(.01,3,.001,2e-12,-1e8)
    assert abs(tighter/modes['0.001']-1)<1e-7
    for case in cases:
        f=case["f"]
        _,ys,ad,_,_=geometry(f,3.)
        kcheck=.005*P*ad/cosh(ys)**(1-P)
        case["finite_k_check"]=dict(kappa=kcheck,
            rms_over_longwave=finite(f,3.,kcheck,start=-1e9))
        assert abs(case["finite_k_check"]["rms_over_longwave"]-1)<.002
    return dict(w_dust=W,normalization=th.AS,decay_derivative=th.NS_DERIV,
                control=passive,cases=cases,finite_k_rms_over_prediction_at_thermal=modes,
                refinement_relative=abs(tighter/modes['0.001']-1))


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
