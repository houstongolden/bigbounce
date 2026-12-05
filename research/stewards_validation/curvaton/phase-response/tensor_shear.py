"""Finite Fourier-band variance of the tensor shear on contracting FLRW time slices."""
import json

import numpy as np
from scipy.integrate import quad
from scipy.special import hankel1, h1vp

from tilted import HERE, shape


def run():
    model = json.loads((HERE/'tilted.json').read_text())['quasi_dust']
    p, nu, J, C = shape(model['w'])
    mt, qstar = model['MtB'], model['pivot_q']
    # k/(a|H|)=1 for the pivot on the negative-time asymptotic branch.
    xexit = (p/qstar)**(1/(1-p))
    assert xexit > 1e50
    Hexit = p/xexit
    kstar = .05
    def power(q):
        return 8*(C*q**(1.5-nu)/mt)**2
    H10 = 10*p/101
    dT10 = 101**(-1.5*p)/J
    def late(q):
        return power(q)*(dT10/H10)**2/24
    def incoming(q):
        # Canonical positive-frequency solution v=sqrt(pi*tau)/2 H_nu^(1)(q tau),
        # tau=-eta>0; u=v/a. All lengths in t_B; the metric normalization is 8/M^2.
        a = xexit**p
        tau = xexit**(1-p)/(1-p)
        mode = np.sqrt(np.pi*tau)/2*hankel1(nu,q*tau)
        veta = -mode/(2*tau)-np.sqrt(np.pi*tau)/2*q*h1vp(nu,q*tau)
        # H is negative in contraction, du/dt=v'/a²-Hu.
        udot = veta/a**2 + Hexit*mode/a
        return 8/(24*mt**2)*(q**3/(2*np.pi**2))*abs(udot/Hexit)**2
    def integral(func, band):
        return quad(lambda x:func(qstar*np.exp(x)/kstar),
                    *np.log(band),epsabs=0.,epsrel=2e-12)[0]
    bands=[[.0002,.005],[.0002,.2]]
    early=integral(incoming,bands[0])
    late_long,late_full=[integral(late,b) for b in bands]
    # Independent transfer: transport the horizon-exit exact momentum as if k=0
    # for this restricted, already long-wave band.
    growth=(xexit**p / 101**(p/2))**6*(Hexit/H10)**2
    exponent=3-2*nu
    band_factor=(np.exp(exponent*np.log(bands[1][0]/kstar))
                 * np.expm1(exponent*np.log(bands[1][1]/bands[1][0]))/exponent)
    np.testing.assert_allclose(late(qstar)*band_factor,late_full,rtol=1e-12)
    assert abs(early*growth/late_long-1)<.01
    return dict(k_pivot_Mpc_inverse=kstar,restricted_band_Mpc_inverse=bands[0],
                full_band_Mpc_inverse=bands[1],abs_t_exit_over_tB=xexit,
                k_over_aH_restricted_at_exit=[k/kstar for k in bands[0]],
                k_over_aH_full_at_minus10=[qstar*k/kstar/101**(p/2)/H10 for k in bands[1]],
                exit_tensor_shear_over_3H2_restricted=early,
                minus10_tensor_shear_over_3H2_restricted=late_long,
                minus10_tensor_shear_over_3H2_full=late_full,
                gradient_free_transport_vs_longwave_at_minus10=early*growth/late_long-1,
                restricted_exit_ratio_to_inherited_one_percent_budget=early /
                    10**model['max_log10_shear_fraction_at_exit_for_one_percent_at_minus10'])


if __name__=='__main__':
    print(json.dumps(run(),indent=2,allow_nan=False))
