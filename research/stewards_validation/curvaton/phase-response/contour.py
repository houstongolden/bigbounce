"""Independent polar-phase evolution and analytic contour check of delta-N derivatives."""
import json
from math import factorial

import numpy as np
from scipy.integrate import solve_ivp

from nonlinear import HERE, RADIATION, resolved


def final_expansion(offsets, turn, rate, *, return_handoff=False):
    x, v = resolved.INITIAL[:, None] + resolved.DIRECTION[:, None] * offsets
    phase = np.arctan(-v / x)
    phase_span = 2*np.pi*turn - phase

    def integrate(rhs, state):
        sol = solve_ivp(rhs, (0., 1.), np.concatenate(state), method='DOP853',
                        rtol=2e-12, atol=1e-14)
        if not sol.success:
            raise RuntimeError(sol.message)
        return np.split(sol.y[:, -1], len(state))

    def coherent(z, y):
        log_amp, R, n = np.split(y, 3)
        amp2 = np.exp(2*log_amp)
        h = np.sqrt(R*np.exp(-4*n) + amp2/6)
        angle = phase + phase_span*z
        sn, cs = np.sin(angle), np.cos(angle)
        friction = 3*h+rate
        dt_dz = phase_span/(1-friction*sn*cs)
        return np.concatenate([-dt_dz*friction*sn**2,
                               dt_dz*np.exp(4*n)*rate*amp2*sn**2/3, dt_dz*h])

    initial = [np.log(x*x+v*v)/2, np.full_like(x, RADIATION), np.zeros_like(x)]
    log_amp, R0, n0 = integrate(coherent, initial) if turn else initial
    matter = np.exp(2*log_amp+3*n0)/6
    if return_handoff:
        return matter, R0, n0
    dn = resolved.N_END - n0

    def fluid(z, y):
        loss, R = np.split(y, 2)
        n = n0 + dn*z
        dust = matter*np.exp(n-loss)
        loss_rate = dn*rate*np.exp(2*n)/np.sqrt(R+dust)
        return np.concatenate([loss_rate, loss_rate*dust])

    loss, rend = integrate(fluid, [np.zeros_like(x), R0])
    if np.max(np.abs(matter*np.exp(resolved.N_END-loss)/rend)) > 1e-10:
        raise ValueError("Residual curvaton energy at the final slice exceeds tolerance")
    return np.log(rend)/4


def response(radius, samples, turn=100, rate=resolved.D):
    angle = 2*np.pi*np.arange(samples)/samples
    expansion = final_expansion(radius*np.exp(1j*angle), turn, rate)
    derivs = [factorial(j)*np.mean(expansion*np.exp(-1j*j*angle))/radius**j
              for j in range(1, 4)]
    assert all(abs(x.imag)<1e-6*(1+abs(x.real)) for x in derivs)
    a,b,c = [v.real for v in derivs]
    return dict(N1=a, N2=b, N3=c, f_local=5*b/(6*a*a), g_local=25*c/(54*a**3))


def main():
    real = json.loads((HERE/'results.json').read_text())['step_0002']
    rows = [response(r,n) for r,n in ((.001,12),(.002,20))]
    for row in rows:
        for key in row:
            np.testing.assert_allclose(row[key], real[key][-1], rtol=3e-5, atol=1e-7)
    return dict(turn=100, contours=[[.001,12],[.002,20]], results=rows)


if __name__=='__main__':
    print(json.dumps(main(), indent=2, allow_nan=False))
