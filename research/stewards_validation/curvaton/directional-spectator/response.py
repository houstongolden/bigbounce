"""Classical Bianchi-I test-field transfer at fixed stop-slice physical pivot."""
import json
from math import exp, expm1, log, pi, sqrt
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import hankel1,h1vp

HERE=Path(__file__).resolve().parent
record=json.loads((HERE.parent/"smoothing/results.json").read_text())
bg=record["cases"][-1]
ed=1.5*(1+record["w_dust"])
ee=1.5*(1+bg["we"])
rs=bg["k_over_a_absH_at_switch"]*sqrt(1-bg["f"])
stop=log(1e-8/bg["f"])/(2*ee)
nu=(3-ed)/(2*(ed-1))
axes=np.array([-.5,-.5,1.])

def beta_unit(n):
    stiff=expm1((3-ee)*stop)/(3-ee)
    return (expm1((3-ed)*n)/(3-ed) if n<0 else expm1((3-ee)*n)/(3-ee))-stiff

def amplitude(shear,mu,prep=100.,shift=0.,tol=3e-11):
    start=log(prep/rs)/(1-ed)
    # Coordinates rescaled by a constant unit-determinant axial stretch.
    momenta=np.array([sqrt(1-mu*mu),0.,mu])*np.exp(shift*axes)
    def wave(n):
        return np.linalg.norm(momenta*np.exp(-(shear*beta_unit(n)+shift)*axes))
    K=wave(start)
    x=prep*K/(ed-1)
    H=hankel1(nu,x)
    # State = a_i sqrt(k) delta_sigma and its N derivative.
    u=sqrt(pi*x/(4*K))*H
    du=u*(1+(1-ed)*(.5+x*h1vp(nu,x)/H))
    for left,right,eps in [(start,0.,ed),(0.,stop,ee)]:
        def ode(n,v):
            r=rs*exp((1-eps)*n)
            return [v[1],(3-eps)*v[1]-(r*wave(n))**2*v[0]]
        sol=solve_ivp(ode,(left,right),[u,du],method="DOP853",rtol=tol,atol=tol*.01)
        assert sol.success
        u,du=sol.y[:,-1]
    # a_i/a_B follows the matched sharp history. M*t_d in reduced Planck units.
    a_i=bg["f"]**(-1/(2*ee))*exp(-start)
    mtd=sqrt(3)/(ed*sqrt(bg["rho_unreduced"])*8*pi)
    return abs(u)*bg["kappa"]/(a_i*mtd*sqrt(2)*pi)

def main():
    base=amplitude(0,0)
    e=.001
    def power(e,mu):
        return (amplitude(e,mu)/base)**2
    def slope(e,mu):
        return (power(e,mu)-power(-e,mu))/(2*e)
    measures={str(mu):slope(e,mu) for mu in [0.,.5,1/sqrt(3),1.]}
    pred=2*nu*beta_unit(-1000)
    assert max(abs(v-pred*(3*float(m)**2-1)/2) for m,v in measures.items())<1e-5
    halved=slope(e/2,1.)
    rescale=amplitude(e,.5,shift=.31)/amplitude(e,.5)-1
    initial=amplitude(e,1.,prep=200)/amplitude(e,1.)-1
    assert abs(rescale)<1e-9 and abs(initial)<1e-8 and abs(halved-pred)<2e-6
    return dict(kappa=bg["kappa"],rho_stop_over_rhoc=1e-8,stop_N=stop,prep_N=log(100/rs)/(1-ed),
                switch_shear_fraction=e**2/4,stop_shear_fraction=e**2*exp(2*(3-ee)*stop)/4,
                isotropic_rms_over_M=base,power_ratios={str(mu):power(e,mu) for mu in [0.,.5,1.]},
                centered_power_slope=measures,half_step_axial_slope=halved,early_strain_per_e=beta_unit(-1000),
                deep_exit_axial_prediction=pred,coordinate_shift_fraction=rescale,prep_change_fraction=initial)
if __name__=="__main__":
    print(json.dumps(main(),indent=2))
