"""Compare phase-resolved and dust-averaged quadratic curvaton decay on a flat initial slice."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import continuous_decay as old

D=old.gamma
A_S=2.09890e-9
N_END=14
TURNS=[1,3,8,20,50,100]
onset=json.loads((HERE.parent/"vector-source/mass-onset.json").read_text())
F=np.diag([1.,3.])@np.array(onset["checks"][0]["fundamental"])
INITIAL=F@np.array([.02,0.])
DIRECTION=F@np.array([onset["plateau_position"],onset["plateau_velocity_over_H0"]])


def average(N,rad,dust,end=N_END,decay_epoch=False):
    # rad and dust are physical dimensionless densities at the transition.
    R=rad*np.exp(4*N); matter=dust*np.exp(3*N)
    def rhs(n,y):
        u,r=y
        sm= matter*np.exp(n-u)
        rate=D*np.exp(2*n)/np.sqrt(sm+r)
        return rate,rate*sm
    def crossing(n,y):
        u,r=y
        return np.exp(-2*n)*np.sqrt(r+matter*np.exp(n-u))-D
    run=solve_ivp(rhs,(N,end),[0,R],method="DOP853",rtol=2e-11,atol=1e-13,
                  events=crossing if decay_epoch else None)
    assert run.success
    u,r=run.y[:,-1]
    assert matter*np.exp(end-u)/r<1e-20
    if decay_epoch:
        assert len(run.t_events[0])==1
        return float(run.t_events[0][0])
    return np.log(r)/4


def propagate(x,radiation,tol,turns,decay_epoch=False):
    s,v=x
    h0=np.sqrt(radiation+np.dot(x,x)/6)
    def rhs(t,y):
        s,v,R,N,h=y
        hF=np.sqrt(R+(s*s+v*v)/6)
        return [v,-(3*hF+D)*v-s,-4*hF*R+D*v*v/3,hF,-2*R-v*v/2]
    def maximum(t,y):
        return y[1]
    maximum.direction=-1
    sol=solve_ivp(rhs,(0,(max(turns)+2)*2*np.pi),[s,v,radiation,0,h0],events=maximum,
                  method="DOP853",rtol=tol,atol=[tol*1e-5,tol*1e-5,tol*1e-9,tol*1e-4,tol*1e-6])
    assert sol.success
    out=[]
    for n in turns:
        s,v,R,N,hray=sol.y_events[0][n-1]
        rho=(s*s+v*v)/6; hf=np.sqrt(rho+R)
        out.append((average(N,R,rho,decay_epoch=decay_epoch),1/hf,hray/hf-1))
    return np.array(out)


def compare(x,radiation,tol,step,turns):
    def evolution(x):
        sf=np.dot(x,x)/6
        return np.r_[average(0,radiation,sf),propagate(x,radiation,tol,turns)[:,0]]
    baseline=evolution(x)
    derivatives=[]
    for axis in np.eye(2):
        a,b,c,d=[evolution(x+i*step*axis) for i in [-2,-1,1,2]]
        derivatives.append((a-8*b+8*c-d)/(12*step))
    grad=np.array(derivatives).T
    return baseline,grad


def main():
    radiation=1-np.dot(INITIAL,INITIAL)/6
    base,grad=compare(INITIAL,radiation,1e-10,4e-5,TURNS)
    check,second=compare(INITIAL,radiation,2e-11,2e-5,[100])
    hist=propagate(INITIAL,radiation,2e-11,TURNS)
    np.testing.assert_allclose(grad[-1],second[-1],rtol=2e-6)
    np.testing.assert_allclose(grad[-2],grad[-1],rtol=3e-5)
    baseline_rate=old.check(4800,.002,12.5)[0]/(.02*1.5)
    old_numeric=(average(0,old.radiation,(.02+2e-5)**2/6)-average(0,old.radiation,(.02-2e-5)**2/6))/4e-5
    np.testing.assert_allclose(old_numeric,baseline_rate,rtol=1e-6)
    rows=[]
    for key,N,g in zip([0,*TURNS],base,grad):
        derivative=g@DIRECTION
        rows.append(dict(positive_maximum=key,expansion_up_to_common_constant=N,
                         gradient=g.tolist(),plateau_derivative=derivative,required_plateau_rms=np.sqrt(A_S)/abs(derivative)))
    # Separate control: keep the exit phase but impose the historical 0.02 energy amplitude.
    rescaled=INITIAL*(old.s0/np.linalg.norm(INITIAL))
    _,control=compare(rescaled,old.radiation,1e-10,4e-5,[100])
    return dict(historical_energy_control=dict(initial=rescaled.tolist(),radiation=old.radiation,
                    averaged_gradient=control[0].tolist(),resolved_gradient=control[1].tolist(),
                    ratio=(control[1]@DIRECTION)/(control[0]@DIRECTION)),rate=D,initial=INITIAL.tolist(),sigma_energy_over_3M2m2=np.dot(INITIAL,INITIAL)/6,
                fixed_radiation=radiation,phase_at_exit_rad=float(np.arctan2(INITIAL[1],INITIAL[0])),
                entropy_direction=DIRECTION.tolist(),legacy_derivative=baseline_rate,
                H_inverse_at_turns=hist[:,1].tolist(),raychaudhuri_relative_error=hist[:,2].tolist(),
                rows=rows,fine_gradient=second[-1].tolist(),fine_N=check[-1],
                linear_gain_ratio=rows[-1]["plateau_derivative"]/rows[0]["plateau_derivative"])


if __name__=="__main__":print(json.dumps(main(),indent=2))
