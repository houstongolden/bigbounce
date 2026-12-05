"""Residual free-field beat phase on the phase-matched decay background."""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.special import roots_legendre

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from match import A, D, TURN, early, quantities

EPOCHS = (1., .1, .02)
BAND = (.0003, .003, .01, .03)


def measure():
    field, _ = early(0., 2e-10)
    nodes, weights = roots_legendre(64)
    for turn in TURN:
        t = field.t_events[0][turn-1]
        n0 = field.sol(t)[3]
        s,v,rad,n = field.sol(t + np.pi*nodes)[:4]
        c = weights @ (np.exp(3*(n-n0))*(s*s+v*v)/6)/2
        r = weights @ (np.exp(4*(n-n0))*rad)/2

        def rhs(n, state):
            h, c, r, decay = quantities(state[:2])
            return [-3-decay, -4+decay*c/r, np.exp(-2*n)/(2*A*A*h)]

        def event(target):
            return lambda n,state: quantities(state[:2])[0]/D-target

        sol = solve_ivp(rhs,(n0,13),[np.log(c),np.log(r),0.],method='DOP853',
                        rtol=2e-11,atol=1e-13,dense_output=True,max_step=.08,
                        events=[event(target) for target in EPOCHS])
        assert sol.success
        for target, events in zip(EPOCHS,sol.t_events):
            end, = events
            coefficient = sol.sol(end)[2]
            for q in BAND:
                def scales(n):
                    x = q*np.exp(-n)/A
                    h = quantities(sol.sol(n)[:2])[0]
                    return x,x*x/h

                def frequency(n):
                    x, rate = scales(n)
                    return rate/(1+np.hypot(1,x))

                phase = coefficient*q*q
                exact = quad(frequency,n0,end,epsabs=1.e-15)[0]
                x, rate = scales(n0)
                assert exact <= phase*(1+1e-12)
                assert exact >= phase*2/(1+np.hypot(1,x))*(1-1e-12)
                assert np.isclose(quad(lambda n: scales(n)[1]/2,n0,end)[0],
                                  phase,rtol=1e-9,atol=1e-15)
                yield dict(turn=turn,H_over_Gamma=target,q=q,x_match=x,
                           rate_match=rate,x_end=scales(end)[0],rate_end=scales(end)[1],
                           phase_rad=phase,exact_dispersion_rad=exact,
                           q_at_point1_rad=np.sqrt(.1/coefficient))


if __name__ == '__main__':
    rows = list(measure())
    writer = csv.DictWriter(sys.stdout,fieldnames=rows[0])
    writer.writeheader()
    writer.writerows(rows)
