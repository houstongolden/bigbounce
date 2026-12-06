"""Independent cosmic-time check of a radiation-inclusive homogeneous expansion."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from run import ALP, CUT, RADIATION, VACUUM, coupled

START=-math.log(3001)
REC=-math.log1p(ALP.Z_REC)

def reference(angle,mass,vacuum,max_step=math.inf):
    q=10**mass/ALP.H0_EV

    def densities(x,theta,v):
        # Independent of the ln(a) formulation in the production solver.
        alpx=v*v/6+(2/3)*q*q*np.sin(theta/2)**2
        return alpx,.315*np.exp(-3*x)+RADIATION*np.exp(-4*x)+vacuum+alpx

    def rhs(_time,state):
        _,tot=densities(*state)
        h=math.sqrt(tot)
        _,theta,v=state
        return h,v,-3*h*v-q*q*math.sin(theta)

    def stop(_time,state):
        return state[0]

    stop.terminal=True
    stop.direction=1
    sol=solve_ivp(rhs,(0,4),(START,angle,0),events=stop,method="DOP853",
                  rtol=1e-10,atol=1e-13,dense_output=True,max_step=max_step)
    assert sol.success and sol.t_events[0].size==1
    rec=brentq(lambda t:sol.sol(t)[0]-REC,0,sol.t[-1],xtol=1e-15)
    e,h=densities(*sol.y)
    top=float(np.max(e[:-1]/h[1:]))
    low=float(np.max(e/h))
    if low<CUT<=top:
        near=e[:-1]/h[1:]>=CUT
        grid=np.linspace(sol.t[:-1][near],sol.t[1:][near],513).T
        sub_e,sub_h=densities(*sol.sol(grid.ravel()).reshape(3,*grid.shape))
        low=max(low,float(np.max(sub_e/sub_h)))
        top=max(float(np.max(sub_e[:,:-1]/sub_h[:,1:])),float(np.max(e[:-1][~near]/h[1:][~near],initial=0.)))
    return np.array([sol.sol(rec)[1]-sol.y[1,-1],e[-1]/h[-1],low,top,math.sqrt(h[-1])])

def verify(pairs,vacuums,expected):
    maxima=np.zeros(3)
    decided=0
    for (angle,mass),vacuum,wanted in zip(pairs,vacuums,expected):
        actual=reference(angle,mass,vacuum)
        for step in (.0003,.00003):
            if not actual[2]<CUT<=actual[3]:
                break
            actual=reference(angle,mass,vacuum,max_step=step)
        maxima=np.maximum(maxima,abs(actual[[0,1,4]]-wanted[[0,1,4]]))
        if actual[2]>=CUT or actual[3]<CUT:
            assert (actual[2]>=CUT)==(wanted[2]>=CUT),(angle,mass)
            decided+=1
    assert np.all(maxima<[1e-5,1e-5,1e-3]),maxima
    return {"draws":len(expected),"agree":decided,"indeterminate":len(expected)-decided,
            "max_delta_theta_difference_rad":maxima[0],"max_today_fraction_difference":maxima[1],
            "max_h0_ratio_difference":maxima[2]}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("fixed","no_radiation","radiation"):
        parser.add_argument(key,type=Path)
    args=parser.parse_args()
    with np.load(args.fixed) as fixed,np.load(args.no_radiation) as old,np.load(args.radiation) as new:
        pairs=np.column_stack((fixed["angle"],fixed["log_mass"]))
        r=new["radiation"]
        near=np.argsort(np.minimum(abs(r[:,2]-CUT),abs(r[:,3]-CUT)))[:32]
        sample=np.random.default_rng(71).choice(len(r),64,replace=False)
        ids=np.unique(np.r_[near,sample])
        # Historical comparison code must retain the zero-radiation mode.
        for i in sample:
            actual=np.array(coupled.trajectory(pairs[i]))
            assert np.allclose(actual,old["coupled"][i],atol=1e-10,rtol=0),i
        first=verify(pairs[ids],np.full(len(ids),VACUUM),r[ids])
        last=verify(pairs[new["targets"]],new["matched_vacuum"],new["matched"])
    print(json.dumps({"zero_radiation_regression_draws":len(sample),"full_scan_reference":first,
                      "matched_h0_reference":last},indent=2))
