"""Direct proper-time control for the cubic paper's unsourced fundamental."""
from math import exp,sqrt
from scipy.integrate import solve_ivp
import numpy as np
import proper_replay as bg

# The cubic packet's own decimal seed, distinct from the axial calibration.
bg.seed=1.7725104203235656e-6
k=8.906660565627987e-6
unit=1.094606789093913e-5
A0,P0=.8192279148168076,-.46656965309535636
X0=(.1+sqrt(.01+60*(1e-8-3*bg.seed**2)))/30
initial=[0,sqrt(2*X0),0,0,0]
def early(t,x):
    return x[0]+.16
early.terminal=True

def end(t,x):
    return bg.profiles(x[0])[0]-1
end.terminal=True
end.direction=-1

def run(method):
    opts=dict(rtol=6e-14,atol=1e-20,method=method)
    left=solve_ivp(bg.background,(0,-1000),initial,events=early,**opts)
    right=solve_ivp(bg.background,(0,2),initial,events=end,**opts)
    assert left.status==right.status==1
    t0,t1=left.t[-1],right.t[-1]
    def augmented(t,x):
        _,y,_,N,S,A,P,*_=x
        V=exp(3*N)
        F=1+2e6*(y*y/2)**3
        K=k*exp(-N-2*S)
        return [*bg.background(t,x[:5]),P*unit/V,-V*F*K*K*A/unit,
                1/V,V*F*K*K,sqrt(F)*K]
    # Use the separately integrated dense background to avoid drift on reversal.
    def evolve(t,x):
        state=(back if t<0 else ahead).sol(t)
        return augmented(t,[*state,*x])[5:]
    back=solve_ivp(bg.background,(0,t0),initial,dense_output=True,**opts)
    ahead=solve_ivp(bg.background,(0,t1),initial,dense_output=True,**opts)
    assert back.success and ahead.success
    state=np.array([A0,P0,0,0,0])
    for interval in [(t0,0),(0,t1)]:
        sol=solve_ivp(evolve,interval,state,**opts)
        assert sol.success
        state=sol.y[:,-1]
    A,P,L,I,phase=state
    B=L*I
    bound=(L*abs(P0)*unit+B*A0)/(1-B)
    assert 0<A0-A<=bound<.003 and P<P0 and 9*B<.004
    print(method,"duration",t1-t0,"A P",A,P,"loss",A0-A,
          "variation bound",bound,"LI",B,"principal phase",phase)
    return state

np.testing.assert_allclose(run('DOP853'),run('Radau'),rtol=2e-8,atol=1e-17)
