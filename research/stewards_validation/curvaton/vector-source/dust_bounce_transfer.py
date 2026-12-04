"""Massless test entropy mode on a specified effective dust-bounce metric."""
import json
from pathlib import Path

import numpy as np
from scipy.integrate import quad, solve_ivp

ROOT = Path(__file__).resolve().parent


def solve(k, initial=-1e7, final=1000., tol=2e-11):
    # a_B = t_B = 1. Evolve g = 3 sqrt(2) k^(3/2) sigma from the
    # asymptotic dust positive-frequency state; y = asinh(t/t_B).
    eta = -3*(-initial)**(1/3)
    a = (-initial)**(2/3)
    phase = np.exp(-1j*k*eta)
    v = 1-1j/(k*eta)
    g = 3*k/a*phase*v
    gdot = 3*k/a*phase*((1j/(k*eta**2)-1j*k*v)/a-2*v/(3*initial))
    def rhs(y, state):
        u, uy = state
        return uy, -np.tanh(y)*uy-k*k*np.cosh(y)**(2/3)*u
    result = solve_ivp(rhs,(np.arcsinh(initial),np.arcsinh(final)),
                       [g,np.hypot(initial,1)*gdot],method="DOP853",rtol=tol,
                       atol=tol*np.max(np.abs([g,gdot*initial]))*.01)
    if not result.success:
        raise RuntimeError(result.message)
    return result.y[:,-1]


def run():
    parent = json.loads((ROOT/"pivot-matching-results.json").read_text())
    rms = parent["required_delta_s_osc_rms_per_log_k"]
    time = 1/(6*rms)
    rho = 4/(3*time*time)
    results = []
    final = 1000.
    zero = np.pi/2+np.arctan(final)
    for k in (.03,.01,.003,.001,.0003):
        g, gy = solve(k)
        earlier = solve(k,initial=-1e8)[0]
        tighter = solve(k,tol=2e-12)[0]
        a = (1+final**2)**(1/3)
        gd = gy/np.hypot(1.,final)
        observed = (a**3*(g*gd.conjugate()-g.conjugate()*gd)).imag/(18*k**3)
        results.append(dict(k_tb_over_ab=k,finite_time_to_k0_rms_ratio=abs(g)/zero,
            earlier_start_relative_amplitude=abs(abs(earlier/g)-1),
            tighter_relative_amplitude=abs(abs(tighter/g)-1),wronskian_ratio=observed))
    integral, _ = quad(lambda t:1/(1+t*t),-np.inf,np.inf)
    assert abs(integral-np.pi)<1e-12
    assert max(r["earlier_start_relative_amplitude"] for r in results)<1e-7
    assert max(r["tighter_relative_amplitude"] for r in results)<1e-8
    assert max(abs(r["wronskian_ratio"]-1) for r in results)<1e-5
    assert abs(results[-1]["finite_time_to_k0_rms_ratio"]-1)<2e-5
    assert all(x["finite_time_to_k0_rms_ratio"]<y["finite_time_to_k0_rms_ratio"]
               for x,y in zip(results,results[1:]))
    return dict(final_t_over_tb=final,zero_mode_integral=integral,
        final_to_plateau_k0_ratio=zero/np.pi,finite_k=results,
        required_tb_reduced_planck=time,required_rho_c_reduced_planck4=rho,
        required_rho_c_unreduced_planck4=rho/(8*np.pi)**2,
        example_rho_c_unreduced_planck4=.41,
        required_post_plateau_gain_at_example=np.sqrt(rho/(.41*(8*np.pi)**2)),
        example_field_rms_in_reduced_planck=np.sqrt(3*.41*(8*np.pi)**2)/12)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
