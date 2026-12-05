"""Newtonian-gauge KG + radiation perturbations, then cycle-averaged decaying fluid."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from benchmark import A,D,R,phase,quantities

TURN=[20,50,100,200]


def early(k,tol,direction=None,*,decay=None):
    s,v=phase["initial"]; u,w=phase["entropy_direction"] if direction is None else direction
    delta=(s*u+v*w)/3
    ur=(-delta/3-v*u/3)*3/(4*R)
    def rhs(t,Y):
        s,v,rad,N,u,w,dr,ur,phi=Y
        h=np.sqrt(rad+(s*s+v*v)/6)
        l2=(k/(A*np.exp(N)))**2
        phid=-h*phi+v*u/2+2*rad*ur/h
        hdot=-2*rad-v*v/2
        rate,beta=(D,0.) if decay is None else decay(rad)
        rate_delta=beta*dr
        source=rate/(3*rad)
        return [v,-(3*h+rate)*v-s,-4*h*rad+rate*v*v/3,h,
                w+v*phi,-(3*h+rate)*w-(1+l2)*u+3*v*phid-(s+rate*v)*phi-rate*rate_delta*v,
                -4*l2*ur/(3*h)+4*phid+source*(2*v*w+v*v*(phi-dr+rate_delta)),
                (h+hdot/h)*ur+h*(dr/4+phi)+source*(.75*h*v*u-v*v*ur),phid]
    def maximum(t,y): return y[1]
    maximum.direction=-1
    sol=solve_ivp(rhs,(0,(max(TURN)+2)*2*np.pi),[s,v,R,0,u,w,0,ur,0],rtol=tol,atol=tol*1e-8,
                  method="DOP853",events=maximum,dense_output=True)
    assert sol.success
    s,v,rad,N,u,w,dr,ur,phi=sol.y
    h=np.sqrt(rad+(s*s+v*v)/6)
    terms=np.array([(k/(A*np.exp(N)*h))**2*phi,1.5*v*u/h+6*rad*ur/h**2,
                    ((s*u+v*w)/2+1.5*rad*dr)/h**2])
    err=np.max(abs(terms.sum(axis=0))/(1+abs(terms).sum(axis=0)))
    return sol,err


def late(k,sol,turn,tol):
    t=sol.t_events[0][turn-1]
    N=sol.sol(t)[3]
    # Average physical stress on a common coordinate-time window, remove leading secular dilution.
    node,weights=roots_legendre(64)
    s,v,rad,n,u,w,dr,ur,phi=sol.sol(t+np.pi*node)
    c3=np.exp(3*(n-N)); r4=np.exp(4*(n-N))
    mean=lambda f:(weights@f)/2
    c=mean(c3*(s*s+v*v)/6); r=mean(r4*rad)
    h=np.sqrt(c+r)
    dc=mean(c3*(s*u+v*w)/3)/c
    uc=h*mean(c3*v*u/3)/c
    dr=mean(r4*rad*dr)/r
    ur=mean(r4*rad*ur)/r
    phi=mean(phi)
    K=(k/(A*np.exp(N)*h))**2
    constraint=K*phi+4.5*(c*uc+4*r*ur/3)/h**2+1.5*(c*dc+r*dr)/h**2
    delta_ur=-constraint*h*h/(6*r)
    def rhs(n,y):
        h,c,r,d=quantities(y[:2])
        dc,dr,uc,ur,phi=y[2:]
        K=(k/(A*np.exp(n)*h))**2
        ell=1-(3*c+4*r)/2
        pn=-phi+1.5*(c*uc+4*r*ur/3)
        return [-3-d,-4+d*c/r,-K*uc+3*pn-d*phi,-4*K*ur/3+4*pn+d*c/r*(dc-dr+phi),
                (ell-1)*uc+phi,ell*ur+dr/4+phi+d*c/r*(.75*uc-ur),pn]
    def event(target):
        def cross(n,y):return quantities(y[:2])[0]/D-target
        return cross
    finish=solve_ivp(rhs,(N,13),[np.log(c),np.log(r),dc,dr,uc,ur+delta_ur,phi],rtol=tol,
                     atol=tol*1e-6,method="DOP853",max_step=.08,events=[event(q) for q in (1,.1,.02)])
    assert finish.success
    z=[]
    for ev in finish.y_events:
        y=ev[0]; _,c,r,_=quantities(y[:2])
        z.append(float(-y[-1]+(c*y[2]+r*y[3])/(3*c+4*r)))
    hh,cc,rr,_=quantities(finish.y[:2])
    dc_f,dr_f,uc_f,ur_f,pf=finish.y[2:]
    terms=np.array([(k/(A*np.exp(finish.t)*hh))**2*pf,4.5*(cc*uc_f+4*rr*ur_f/3),
                    1.5*(cc*dc_f+rr*dr_f)])
    residual=float(np.max(abs(terms.sum(axis=0))/(1+abs(terms).sum(axis=0))))
    return dict(turn=turn,m_over_H=1/h,k_over_aH_at_match=np.sqrt(K),max_fluid_constraint=residual,delta_ur=delta_ur,matched_dc=dc,matched_uc=uc,
                N_at_epochs=[float(v[0]) for v in finish.t_events],zeta=z)


def main():
    rows=[]
    for k in (0.,1e-9,.0003):
        sol,err=early(k,2e-10)
        matches=[late(k,sol,n,2e-10) for n in TURN]
        row=dict(k=k,max_KG_constraint=err,matches=matches)
        fine,ef=early(k,4e-11)
        repeat=late(k,fine,TURN[-1],4e-11)
        row["step_change"]=np.subtract(repeat["zeta"],matches[-1]["zeta"]).tolist()
        assert err<1e-7 and max(abs(np.array(row["step_change"])))<2e-6
        assert matches[-1]["max_fluid_constraint"]<1e-7
        if k==0:
            expected=phase["rows"][-1]["plateau_derivative"]
            assert abs(matches[-1]["zeta"][-1]-expected)<2e-5
        rows.append(row)
    return dict(epochs_H_over_Gamma=[1,.1,.02],normalization="unit initial plateau perturbation",rows=rows)

if __name__=="__main__": print(json.dumps(main(),indent=2))
