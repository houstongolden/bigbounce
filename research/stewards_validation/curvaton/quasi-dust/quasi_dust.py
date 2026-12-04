"""Long-wave vacuum entropy and tensor benchmark. Run with NumPy and SciPy."""
import json
from math import gamma, pi, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.special import hankel1, h1vp

AS = 2.09890e-9
NS_DERIV = 20.42481


def equation_of_state(ns):
    delta = ns - 1
    return delta / (12 - 3*delta)


def shape(w):
    p = 2/(3*(1+w))
    q = p/(1-p)
    nu = q - 0.5
    integral = sqrt(pi)*gamma((3*p-1)/2)/gamma(3*p/2)
    coefficient = 2**nu*gamma(nu+1)*(1-p)**q*integral/(sqrt(2)*pi**1.5)
    return p, nu, integral, coefficient


def finite_mode(w,k,initial,final=1000,tol=2e-11):
    p,nu,J,C = shape(w)
    # Units t_B=a_B=1. Match the full normalized incoming Hankel solution
    # on the asymptotic power-law metric. An overall constant phase cancels.
    tau = (-initial)**(1-p)/(1-p)
    a = (-initial)**p
    v = sqrt(pi*tau)/2*hankel1(nu,k*tau)
    v_eta = -v/(2*tau)-sqrt(pi*tau)/2*k*h1vp(nu,k*tau)
    u = v/a
    du = v_eta/a**2 - p/initial*u
    y0, y1 = np.arcsinh([initial,final])
    def rhs(y,s):
        field,velocity=s
        return velocity, -(3*p-1)*np.tanh(y)*velocity-k*k*np.cosh(y)**(2-2*p)*field
    sol=solve_ivp(rhs,(y0,y1),[u,du*np.cosh(y0)],rtol=tol,atol=tol*1e-3,method='DOP853')
    assert sol.success
    field,velocity=sol.y[:,-1]
    normalized=k**1.5*abs(field)/(sqrt(2)*pi)
    fraction=(0.5+quad(lambda x:(1+x*x)**(-1.5*p),0,final)[0]/J)
    wron=(1+final**2)**(1.5*p)/np.cosh(y1)*(field*velocity.conjugate()-field.conjugate()*velocity)
    return dict(kappa=k,initial=initial,final=final,rms=normalized,
                rms_over_same_time_asymptote=normalized/(fraction*C*k**(1.5-nu)),
                wronskian_error=abs(wron-1j))


def run():
    w=equation_of_state(.9649)
    p,nu,J,C=shape(w)
    tilt=3-2*nu
    assert abs(shape(0)[3]-1/6)<1e-14
    integral=quad(lambda y: np.cosh(y)**(1-3*p),0,50)[0]*2
    assert abs(J-integral)<1e-11
    densities=[]
    for k in (.01,1e-4,1e-8,1e-20):
        # Dimensionless scalar variance = scale * rho_c/m_Pl^4.
        scale=C*C*k**tilt*(3*(1+w)**2/4)*(8*pi)**2
        densities.append(dict(kappa=k,scalar_match_rho_unreduced=AS/(NS_DERIV**2*scale),
                              tensor_upper_rho_unreduced=.036*AS/(8*scale)))
    modes=[finite_mode(w,k,-1e7) for k in (.003,.001,.0003)]
    extra=finite_mode(w,.0003,-1e8,tol=1e-11)
    slope=2*np.log(modes[-1]['rms']/modes[-2]['rms'])/np.log(.0003/.001)
    assert abs(modes[-1]['rms_over_same_time_asymptote']-1)<2e-5
    assert abs(extra['rms']/modes[-1]['rms']-1)<1e-7
    assert abs(slope-tilt)<.0005
    return dict(ns=.9649,w=w,w_68_from_tilt=[equation_of_state(n) for n in (.9649-.0042,.9649+.0042)],
                p=p,nu=nu,J=J,C=C,dust_coefficient=shape(0)[3],tilt=tilt,
                r_undamped=8/NS_DERIV**2,densities=densities,finite_modes=modes,
                initial_time_and_tolerance_check=extra,finite_k_power_slope=slope)


if __name__=='__main__':
    Path(__file__).with_name('quasi-dust-results.json').write_text(json.dumps(run(),indent=2)+'\n')
