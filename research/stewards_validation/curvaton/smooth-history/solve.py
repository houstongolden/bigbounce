"""Thermally normalized canonical entropy mode on a smooth effective history."""
from pathlib import Path
import json
import sys
from math import asinh,cosh,exp,log,pi,sqrt,tanh

import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.optimize import brentq
from scipy.special import expit, hankel1, h1vp

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"smoothing"))
import transfer as sharp
from transfer import th,P,W,C,J,NU,XR

F,WE=1e-12,3.
YS=-asinh(sqrt(1/F-1))
YR=asinh(XR)


def step(u):
    if u<=0: return 0.
    if u>=1: return 1.
    return expit(1/(1-u)-1/u)


def solve(width,tol=2e-11):
    def w(y):
        return W+(WE-W)*step((y-YS+width)/(2*width))*(1-step((y+width)/(2*width)))
    def p(y):
        return 2/(3*(1+w(y)))
    def rhs(y,v):
        return [p(y)*tanh(y),p(y)/P*cosh(y)*exp(-3*v[0])]
    # Exact constant-w tails start outside the compact transition intervals.
    left=YS-width
    def traverse(points):
        state=[0.,0.]
        for a,b in zip(points,points[1:]):
            sol=solve_ivp(rhs,(a,b),state,rtol=tol,atol=tol*.01,method="DOP853")
            assert sol.success
            state=sol.y[:,-1]
        return state
    peak1=brentq(lambda y:w(y)-1,left,YS+width)
    peak2=brentq(lambda y:w(y)-1,-width,width)
    li,il=traverse([0,-width,YS+width,peak1,left])
    lr,ir=traverse([0,peak2,width,YR])
    ad=exp(li-P*log(cosh(left)))
    ae=exp(lr-P*log(cosh(YR)))
    loga1=traverse([0,-width,YS+width,peak1])[0]
    loga2=traverse([0,peak2])[0]
    # q_shear ∝ cosh²(y) a^-6; compare both maxima plus the bounce.
    def logq(y,la):
        return 2*log(cosh(y))-6*la
    maximum=max(logq(peak1,loga1),logq(peak2,loga2),0.)
    ipre=sharp.integral(P,-left,np.inf)/ad**3-il+ir
    # Independent direct quadratures of the scale factor and kernel.
    cuts=sorted([left,YS+width,-width,0.,width,YR])
    def la_direct(y):
        lo,hi=sorted([0.,y])
        return np.sign(y)*quad(lambda z:p(z)*tanh(z),lo,hi,
                 points=[u for u in cuts if lo<u<hi],epsabs=2e-12)[0]
    idirect=sharp.integral(P,-left,np.inf)/exp(3*(la_direct(left)-P*log(cosh(left))))
    idirect+=sum(quad(lambda y:p(y)/P*cosh(y)*exp(-3*la_direct(y)),a,b)[0]
                 for a,b in zip(cuts,cuts[1:]))
    assert abs(idirect/ipre-1)<1e-8
    # Independent finite-k check on the smooth metric, in t_d=a_B=1 units.
    k_test=3e-8
    xi=1e9
    yi=-asinh(xi)
    tau=xi**(1-P)/((1-P)*ad)
    a=ad*xi**P
    v=sqrt(pi*tau)/2*hankel1(NU,k_test*tau)
    veta=-v/(2*tau)-sqrt(pi*tau)/2*k_test*h1vp(NU,k_test*tau)
    u=v/a
    ud=veta/a**2+P/xi*u
    mode=np.array([log(a),u,a**3*ud],dtype=complex)
    def field_rhs(y,state):
        la,u,momentum=state
        scale=exp(la.real)
        dt=p(y)/P*cosh(y)
        return [p(y)*tanh(y),dt*momentum/scale**3,-dt*k_test**2*scale*u]
    for lo,hi in zip([yi]+cuts[:-1],cuts):
        sol=solve_ivp(field_rhs,(lo,hi),mode,rtol=tol,atol=tol*1e-3,method="DOP853")
        assert sol.success
        mode=sol.y[:,-1]
    expected=C*(k_test/ad)**(1.5-NU)*ad**3*ipre/J
    mode_ratio=k_test**1.5*abs(mode[1])/(sqrt(2)*pi*expected)
    assert abs(mode_ratio-1)<.001
    def duration(center):
        return quad(lambda y:p(y)/P*cosh(y),center-width,center+width)[0]
    def at(d):
        row=th.state(XR,d)
        # Fixed bath density sets a_R; changed A_R implies a_B is smaller by ae.
        k=row["kappa"]*ae
        irad=(J*row["transfer_relative_to_infinite_dust_family"]-J/2-
              sharp.integral(P,0,YR))/ae**3
        rms=C*(k/ad)**(1.5-NU)*ad**3*(ipre+irad)/J/(th.M*row["tB_GeV_inverse"])
        return (th.NS_DERIV*rms)**2,k,row
    root=brentq(lambda d:log(at(d)[0]/th.AS),log(1e-10),log(100.),xtol=1e-13)
    power,k,state=at(root)
    lnxi=log(100*P*ad/k)/(1-P)
    logprep=(2-6*P)*lnxi-6*log(ad)
    return dict(width_y=width,rho_c_unreduced_planck4=exp(root),thermal_kappa=k,
        scalar_power=power,incoming_dust_normalization=ad,outgoing_dust_normalization=ae,
        mode_integral_to_thermal=ipre, finite_kappa=k_test,finite_rms_over_zero_gradient=mode_ratio,
        incoming_duration_over_td=duration(YS),bounce_duration_over_td=duration(0.),independent_integral_relative_error=abs(idirect/ipre-1),
        max_shear_location_y=peak1 if logq(peak1,loga1)==maximum else peak2,
        peak_to_bounce_shear_ratio=exp(maximum),postbounce_local_peak_over_main_peak=exp(logq(peak2,loga2)-maximum),
        max_initial_shear_fraction=.01*exp(logprep-maximum),
        pivot_k_over_a_absH_at_main_peak=k*exp(-loga1)*cosh(peak1)/(P*abs(tanh(peak1))),
        temperature_GeV=state["T_R_GeV"],thermal_a_R=state["a_R"],
        physical_a_B=state["a_B"]/ae)


def main():
    control=sharp.run_case(F,WE)
    cases=[solve(h) for h in (.5,.2,.05,.01,.001)]
    errors=[abs(r["rho_c_unreduced_planck4"]/control["rho_unreduced"]-1) for r in cases]
    assert all(i>j for i,j in zip(errors,errors[1:])) and errors[-1]<.002
    tight=solve(.2,2e-12)
    refinement=abs(tight["rho_c_unreduced_planck4"]/cases[1]["rho_c_unreduced_planck4"]-1)
    assert refinement<1e-8
    return dict(switch_density_fraction=F,reference_sharp=control,cases=cases,
                density_relative_tolerance_change=refinement)

if __name__=="__main__":
    print(json.dumps(main(),indent=2))
