"""Fit the measured scalar amplitude at its physical pivot in a specified quasi-dust history."""
import json
import sys

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from nonlinear import HERE, RADIATION, resolved
from thermal import (MPL_GEV, G_STAR_HOT, G_STAR_S_TODAY, T_GAMMA_GEV,
                     HBARC_GEV_M, K_PIVOT_PER_MPC, MPC_M)
sys.path.insert(0, str(HERE.parent/'quasi-dust'))
from quasi_dust import shape, equation_of_state


def tensor_tail(turn):
    # m dt/a^3, taking a=1 at the start of resolved oscillation.
    d = resolved.D
    def phase(t,y):
        x,v,r,n,tail = y
        h = np.sqrt(r+(x*x+v*v)/6)
        return [v,-(3*h+d)*v-x,-4*h*r+d*v*v/3,h,np.exp(-3*n)]
    def maximum(t,y):
        return y[1]
    maximum.direction = -1
    fid = solve_ivp(phase,(0,(turn+2)*2*np.pi),[*resolved.INITIAL,RADIATION,0.,0.],
                    events=maximum,method='DOP853',rtol=2e-12,atol=1e-15)
    assert fid.success
    x,v,r,n,tail = fid.y_events[0][turn-1]
    matter = (x*x+v*v)*np.exp(3*n)/6
    def fluid(n,y):
        loss,rad,integral = y
        dust = matter*np.exp(n-loss)
        h = np.exp(-2*n)*np.sqrt(rad+dust)
        return [d/h,d/h*dust,np.exp(-3*n)/h]
    end = resolved.N_END
    run = solve_ivp(fluid,(n,end),[0,r*np.exp(4*n),tail],method='DOP853',rtol=2e-12,atol=1e-14)
    assert run.success
    loss,rad,integral = run.y[:,-1]
    assert matter*np.exp(end-loss)/rad<1e-12
    return float(integral + np.exp(-end)/np.sqrt(rad))


def evaluate(ns, tail, decay):
    w = equation_of_state(ns)
    p, nu, J, C = shape(w)
    U = 1000.
    h0tb = p*U/(1+U**2)
    A = (1+U**2)**(p/2)
    alpha = 1 - quad(lambda x:(1+x*x)**(-1.5*p),U,np.inf,epsabs=1e-14)[0]/J
    beta = A**(-3)/(h0tb*J)
    direction = resolved.F @ [alpha,beta]
    dN = np.asarray(decay['rows'][-1]['gradient']) @ direction
    np.testing.assert_allclose(dN, np.asarray(decay['fine_gradient']) @ direction, rtol=1e-8)
    T_tensor = alpha+beta*(1-1/np.sqrt(3)) + beta/np.sqrt(3)*tail
    com_R = np.exp(4*decay['fine_N'])
    dilution = (com_R/RADIATION)**.75
    def map_scale(Mt):
        m = h0tb*MPL_GEV/(3*Mt)
        temp = (90*RADIATION/(np.pi**2*G_STAR_HOT))**.25 * np.sqrt(MPL_GEV*m)
        aosc = T_GAMMA_GEV/temp*(G_STAR_S_TODAY/(G_STAR_HOT*dilution))**(1/3)
        return K_PIVOT_PER_MPC*HBARC_GEV_M/MPC_M*Mt/MPL_GEV*(A*np.sqrt(3))/aosc
    amplitude = lambda Mt: (dN*C*map_scale(Mt)**(1.5-nu)/Mt)**2
    mt = brentq(lambda x:np.log(amplitude(x)/resolved.A_S),1.e4,1.e6)
    exponent=(1.5-nu)/2
    explicit = (dN*C*map_scale(1.)**(1.5-nu)/np.sqrt(resolved.A_S))**(1/(1-exponent))
    np.testing.assert_allclose(explicit,mt,rtol=1e-12)
    q = map_scale(mt)
    # The exit is on the asymptotic contracting branch, |t|/tB >> 1.
    log_xexit = np.log(p/q)/(1-p)
    efolds = p*log_xexit - p*np.log1p(10**2)/2
    log10_shear = -2 - 3*(1-w)*efolds/np.log(10.)
    return dict(w=w,scalar_tilt=1+3-2*nu,tilt_is_input=ns,plateau_slope=dN,
                MtB=mt,pivot_q=q,As=amplitude(mt),rho_c_over_unreduced_mPl4=
                4/(3*(1+w)**2*mt**2*(8*np.pi)**2),tensor_to_plateau=T_tensor,
                conditional_r=8*(T_tensor/dN)**2,efolds_exit_to_minus10=efolds,
                max_log10_shear_fraction_at_exit_for_one_percent_at_minus10=log10_shear)


if __name__=='__main__':
    decay=json.loads((HERE.parent/'phase-resolved-decay/results.json').read_text())
    tail=tensor_tail(100)
    np.testing.assert_allclose(tail,tensor_tail(50),rtol=2e-6)
    dust=evaluate(1.,tail,decay)
    anchor=json.loads((HERE/'thermal.json').read_text())
    np.testing.assert_allclose(dust['pivot_q'],anchor['pivot_q'],rtol=1e-9)
    print(json.dumps(dict(tensor_tail=tail,dust_control=dust,quasi_dust=evaluate(.9649,tail,decay)),
                     indent=2,allow_nan=False))
