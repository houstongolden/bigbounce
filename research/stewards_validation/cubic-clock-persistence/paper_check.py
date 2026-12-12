"""Direct full-state paper replay with a passive synchronized clock."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.integrate import solve_ivp

paper = Path(__file__).resolve().parents[3]/'papers/cubic-boundary-response'
sys.path.insert(0,str(paper/'code'))
from axial_dhost import rhs
from regular_axial import background
from tensor_feedback import feedback_equations

d = json.loads((paper/'data/transport-replay.json').read_text())
import axial_dhost
import regular_axial


def refined(*args,**kwargs):
    kwargs.update(rtol=3e-14,atol=1e-20,max_step=0.0005)
    return solve_ivp(*args,**kwargs)


if sys.argv[1:] == ['refined']:
    # Tighten the two background integrators in this process only.
    axial_dhost.solve_ivp = regular_axial.solve_ivp = refined
sol,axis = background(1.7725104203235656e-6,5e-13)
flow,local = feedback_equations(sol,axis,d['fixed_hubble_unit'],d['fixed_momentum_unit'],d['fixed_k'])


def augmented(t,x):
    alpha = local(t,x[:14])[8][1]
    return np.r_[flow(t,x[:14]),-alpha/sol(t)[1]]


if __name__ == '__main__':
    for method in ('DOP853','Radau'):

        output = solve_ivp(augmented,(d['early_phi'],d['exit_phi']),
                           [0.8192279148168076,-0.46656965309535636]+[0.]*13,
                           method=method,rtol=1e-11,atol=1e-16,t_eval=[0,d['exit_phi']])
        assert output.success
        for t,x in zip(output.t,output.y.T,strict=True):
            H,y,s,*_ = sol(t)
            _,_,_,_,_,A,v,_,(Z,alpha,_),*_ = local(t,x[:14])
            field = 9*x[12]+2*A*Z
            tilt = 4.5*v+(2*(H-s)-2.25*(H+2*s))*A
            kinetic = field+y*alpha*tilt/rhs(t,H,y,s)[1]
            elapsed = field+x[-1]*tilt
            print(method,float(t),'v/A',v/A,'field',field,'kinetic',kinetic,'elapsed',elapsed,'h',x[-1])
        assert abs(field-d['methods'][method]['curvature']) < 1e-10

        # Estimate the minimax displacement from the archived gain, then shoot it.
        delta = -(elapsed+kinetic)/(2*d['methods'][method]['gain_per_initial_a3'])
        x0 = [0.8192279148168076,-0.46656965309535636]+[0.]*13
        x0[12] = delta
        tuned = solve_ivp(augmented,(d['early_phi'],d['exit_phi']),x0,
                          method=method,rtol=1e-11,atol=1e-16)
        assert tuned.success
        w = tuned.y[:,-1]
        _,_,_,_,_,A,v,_,(Z,alpha,_),*_ = local(t,w[:14])
        field2 = 9*w[12]+2*A*Z
        tilt = 4.5*v+(2*(H-s)-2.25*(H+2*s))*A
        kinetic2 = field2+y*alpha*tilt/rhs(t,H,y,s)[1]
        elapsed2 = field2+w[-1]*tilt
        print(method,'tuned',delta,field2,kinetic2,elapsed2)
        assert abs(kinetic2+elapsed2)<1e-11
        assert 5.98e-6 < max(map(abs,(field2,kinetic2,elapsed2))) < 5.99e-6
