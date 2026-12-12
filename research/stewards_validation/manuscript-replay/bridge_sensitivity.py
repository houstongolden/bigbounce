"""Conditional sensitivity of the four active coordinates at fixed linear state."""
import re
from pathlib import Path
import numpy as np
from bridge_scalar import b,src,line,cut,early,end,safe_switch,unit,k0
from cubic_exterior_transfer import bridge_material,curvature
from tensor_feedback import feedback_equations_for_material
from scipy.integrate import solve_ivp

if not __debug__:
    raise RuntimeError("enable assertions")
record=Path(__file__).with_name("bridge-full.txt").read_text()
ref=float(record.splitlines()[0].split()[2])
assert ref>0
blocks=record.split("\nwidth ")[1:]
assert len(blocks)==4
fixed=1.7725104203235656e-6
ns=dict(vars(b),fixed=fixed)
exec(src.replace(line,"seed = fixed"),ns)
seed,ext,interior,axis=ns["legs"]("DOP853")
for block in blocks:
    w=float(block.split()[0])
    l,r=b.RESCALED_CUT-w,b.RESCALED_CUT+w
    bg,_=b.make_bridge(seed,ext,interior,l,r,"DOP853",switch_profile=safe_switch)
    material=bridge_material(bg,axis(r),r,early,end,"DOP853")
    flow,_=feedback_equations_for_material(material,1.0702183593630958e-5,unit,k0)
    def tangent(t,x):
        _,y,V,terms,*_=material(t)
        D,C,B,d,F,G,ai2,_=terms
        q=k0*k0*ai2
        A,P=x[:2]
        v=P*unit/V
        z,p,a,m=x[2:].reshape(4,4)
        u=p*unit/V
        alpha=(D*u-((B-D)*d+4*G*q)*z)/C
        dz=d*z+D*alpha
        xi=u+dz-B*alpha
        dp=V/unit*(4*q*(F*z+G*alpha)-d*xi)
        da=m*unit/V+v*(alpha-2*z)/2+xi*A/4
        dm=V/unit*(-9*q*F*a-1.5*q*A*(2*F*z+G*alpha)+.75*xi*v)
        return np.concatenate(([v,-V*F*q*A/unit],dz,dp,da,dm))/y

    def solve(fn,x,path):
        for lo,hi in zip(path,path[1:]):
            out=solve_ivp(fn,(lo,hi),x,method="DOP853",rtol=8e-12,atol=2e-15)
            assert out.success
            x=out.y[:,-1]
        return x

    for label,start in [("at cut",cut),("early",early)]:
        x=np.fromstring(block.split("required "+label+" ")[1].splitlines()[0],sep=" ")
        idx=[6,7,12,13]
        path=[start,l,r] if start==cut else [start,cut,l,r]
        edge=solve(tangent,np.r_[x[:2],np.eye(4).ravel()],path)
        M=edge[2:].reshape(4,4)
        back=solve(tangent,np.r_[edge[:2],np.eye(4).ravel()],path[::-1])
        N=back[2:].reshape(4,4)
        defect=np.max(abs(M@N-np.eye(4)))
        print("width",w,"start",start,"cond2",np.linalg.cond(M),"inverse norm",np.linalg.norm(N,2),
              "inverse defect",defect,"det",np.linalg.det(M),flush=True)
        assert defect<1e-5 and abs(np.linalg.det(M)-1)<1e-6
        exit_state=solve(tangent,edge,[r,0,end])
        row=np.array([2*exit_state[0],0,9,0])@exit_state[2:].reshape(4,4)
        contributions=row*x[idx]
        gain=sum(abs(contributions))/abs(ref)
        print("contributions",*contributions,"gain",gain,"unit relative threshold",1/gain,flush=True)
        zero=float(re.findall(r'zero higher exit (\S+)',block)[int(start==early)])
        assert abs(zero+sum(contributions)-ref)<1e-8
        if w==.01:
            direct=[]
            for i in idx:
                packet=x.copy()
                packet[i]=0
                direct.append(ref-curvature(solve(flow,packet,path+[0,end]))[0])
            print("direct deletion check",*direct,flush=True)
            np.testing.assert_allclose(contributions,direct,rtol=1e-7,atol=1e-10)
        cancel=x.copy()
        cancel[idx]-=np.sign(row)*abs(x[idx])/gain
        residual=curvature(solve(flow,cancel,path+[0,end]))[0]
        print("negative extreme error",residual,flush=True)
        assert abs(residual)<2e-7*abs(ref)
        # Check an attaining perturbation by propagating the complete equations.
        x[idx]+=np.sign(row)*abs(x[idx])/gain
        result=solve(flow,x,path+[0,end])
        err=curvature(result)[0]-2*ref
        print("positive extreme error",err,flush=True)
        assert abs(err)<2e-7*abs(ref)
