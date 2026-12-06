"""Check coupled trajectories with an independently parameterized time integration."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from run import ALP, CUT, OMEGA_M, VACUUM, baseline

def reference(angle, log_mass, vacuum, max_step=math.inf):
    q = 10**log_mass / ALP.H0_EV

    def rhs(_time, y):
        x, theta, u = y
        h2 = OMEGA_M*math.exp(-3*x)+vacuum + u*u/6 + (2/3)*q*q*math.sin(theta/2)**2
        return math.sqrt(h2), u, -3*math.sqrt(h2)*u-q*q*math.sin(theta)

    def arrive(_time,y):
        return y[0]

    arrive.terminal = True
    arrive.direction = 1
    sol = solve_ivp(rhs,(0.,4.),(baseline.START,angle,0.),events=arrive,
                    dense_output=True,method="DOP853",rtol=1e-10,atol=1e-13,max_step=max_step)
    assert sol.success and sol.t_events[0].size==1
    t_rec=brentq(lambda time:sol.sol(time)[0]-baseline.RECOMBINATION, 0.,sol.t[-1],xtol=1e-15)

    def densities(x,theta,u):
        # Compute energy separately in cosmic time and normalize by H_ref².
        component = u*u/6+q*q*(2*np.sin(theta/2)**2/3)
        h2 = OMEGA_M*np.exp(-3*x)+vacuum+component
        return component,h2

    e,h2=densities(*sol.y)
    lower=float(np.max(e/h2))
    upper=float(np.max(e[:-1]/h2[1:]))
    if lower<CUT<=upper:
        near=e[:-1]/h2[1:]>=CUT
        grid=np.linspace(sol.t[:-1][near],sol.t[1:][near],513).T
        se,sh=densities(*sol.sol(grid.ravel()).reshape(3,*grid.shape))
        lower=max(lower,float(np.max(se/sh)))
        upper=max(float(np.max(se[:,:-1]/sh[:,1:])),float(np.max(e[:-1][~near]/h2[1:][~near],initial=0.)))
    return sol.sol(t_rec)[1]-sol.y[1,-1],e[-1]/h2[-1],lower,upper,math.sqrt(h2[-1])

def check(pairs, vacuums, observed):
    metrics=np.zeros(3)
    decisions=0
    for (angle,mass), vacuum, row in zip(pairs,vacuums,observed):
        got=np.asarray(reference(angle,mass,vacuum))
        if got[2]<CUT<=got[3]:
            got=np.asarray(reference(angle,mass,vacuum,max_step=.0003))
        metrics=np.maximum(metrics,abs(got[[0,1,4]]-row[[0,1,4]]))
        if got[2]>=CUT or got[3]<CUT:
            assert (got[2]>=CUT)==(row[2]>=CUT), (angle,mass,got,row)
            decisions+=1
    assert np.all(metrics < [1e-5,1e-5,1e-3]), metrics
    return {"draws":len(pairs),"classification_agrees":decisions,
            "classification_inconclusive":len(pairs)-decisions,
            "max_delta_theta_error_rad":metrics[0],"max_today_fraction_error":metrics[1],
            "max_h0_ratio_error":metrics[2]}

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixed",type=Path)
    parser.add_argument("coupled",type=Path)
    args=parser.parse_args()
    with np.load(args.fixed) as fixed, np.load(args.coupled) as product:
        pair=np.column_stack((fixed["angle"],fixed["log_mass"]))
        coupled=product["coupled"]
        dist=np.minimum(abs(coupled[:,2]-CUT),abs(coupled[:,3]-CUT))
        cases=np.unique(np.r_[np.argsort(dist)[:32],np.random.default_rng(17).choice(len(pair),64,replace=False)])
        first=check(pair[cases],np.full(len(cases),VACUUM),coupled[cases])
        second=check(pair[product["matched_indices"]],product["matched_vacuum"],product["matched"])
    print(json.dumps({"fixed_physical_densities":first,"fixed_h0_on_original_hits":second},indent=2))
