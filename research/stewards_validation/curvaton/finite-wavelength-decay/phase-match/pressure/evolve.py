"""Cycle-averaged scalar pressure and local kinetic-energy decay on the matched background."""
import json
import sys
from pathlib import Path
from math import exp,sqrt
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from inherited_mode import A,early,late,onset,initial
from match import D


def evolve(q,sol,turn,tol,pressure=True,epochs=(1.,.1,.02),window=False,*,decay=None):
    t=sol.t_events[0][turn-1]
    n0=sol.sol(t)[3]
    nodes,weights=roots_legendre(64)
    s,v,r,n,u,w,dr,ur,phi=sol.sol(t+np.pi*nodes)
    mean=lambda x:weights@x/2
    a3=np.exp(3*(n-n0)); a4=np.exp(4*(n-n0))
    c=mean(a3*(s*s+v*v)/6); rad=mean(a4*r); h=sqrt(c+rad)
    dc=mean(a3*(s*u+v*w)/3)/c
    uc=h*mean(a3*v*u/3)/c
    dr=mean(a4*r*dr)/rad; ur=mean(a4*r*ur)/rad; phi=mean(phi)
    defect=(q/(A*exp(n0)*h))**2*phi+4.5*(c*uc+4*rad*ur/3)/h**2+1.5*(c*dc+rad*dr)/h**2
    ur-=defect*h*h/(6*rad)
    def rhs(n,y):
        lc,lr,dc,dr,uc,ur,phi=y
        c=exp(lc); r=exp(lr); total=c+r
        h=sqrt(total); rate,beta=(D,0.) if decay is None else decay(r)
        d=rate/h; ratio=d*c/r; ell=1-(3*c+4*r)/(2*total)
        rate_delta=beta*dr
        x=q/(A*exp(n)); K=x*x/total
        p=x*x/(4+x*x)*(dc+(3+d)*uc) if pressure else 0.
        pn=-phi+1.5*(c*uc+4*r*ur/3)/total
        return [-3-d,-4+ratio,-K*uc+3*pn-d*(phi+rate_delta)-(3+d)*p,
                -4*K*ur/3+4*pn+ratio*(dc-dr+phi+p+rate_delta),
                (ell-1)*uc+phi+p,ell*ur+dr/4+phi+ratio*(.75*uc-ur),pn]
    def event(target):
        def cross(n,y):return sqrt(exp(y[0])+exp(y[1]))/D-target
        cross.terminal=target==epochs[-1]
        return cross
    run=solve_ivp(rhs,(n0,13),[np.log(c),np.log(rad),dc,dr,uc,ur,phi],
                  method="DOP853",rtol=tol,atol=tol*1e-7,
                  dense_output=window,max_step=.08,events=[event(e) for e in epochs])
    assert run.success and all(len(ev)==1 for ev in run.y_events)
    if window:
        return run
    result=[]
    for (y,), (n,) in zip(run.y_events,run.t_events):
        c,r=np.exp(y[:2]); dc,dr,uc,ur,phi=y[2:]
        K=(q/(A*exp(n)))**2/(c+r)
        terms=np.array([K*phi,4.5*(c*uc+4*r*ur/3)/(c+r),1.5*(c*dc+r*dr)/(c+r)])
        result.append([float(-phi+(c*dc+r*dr)/(3*c+4*r)),float(abs(sum(terms))/(1+sum(abs(terms))))])
    return result

def main():
    q=.0003
    sol,_=early(q,2e-10)
    control=np.array(evolve(q,sol,200,2e-10,False))[:,0]
    np.testing.assert_allclose(control,late(q,sol,200,2e-10)['zeta'],rtol=1e-5,atol=1e-6)
    q=.03
    z=onset(q,initial(q))
    rows=[]
    for turn,tol in [(100,1e-8),(200,1e-8),(200,1e-9)]:
        basis=[]
        for direction in (z.real,z.imag):
            scale=max(abs(direction))
            sol,_=early(q,2e-10,direction/scale)
            result=np.array(evolve(q,sol,turn,tol))
            basis.append(dict(zeta=(scale*result[:,0]).tolist(),constraint=result[:,1].tolist()))
        rows.append(dict(turn=turn,tolerance=tol,quadratures=basis))
    return dict(epochs=[1,.1,.02],q=q,dust_control=control.tolist(),rows=rows)
if __name__=="__main__":print(json.dumps(main(),indent=2))
