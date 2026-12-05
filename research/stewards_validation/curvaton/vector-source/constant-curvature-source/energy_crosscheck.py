"""Fixed-r quadrature, directly squares the kernels at specified sound speeds."""
import json
import numpy as np
from scipy.special import roots_legendre
from integrate import AS, clock


def evaluate(g,cs,n=48):
    node,weight=roots_legendre(n)
    def panel(a,b,log=False):
        if log:
            span=np.log(b/a); v=a*np.exp((node+1)*span/2)
            return v,weight*span*v/2
        return (a+b)/2+(b-a)*node/2,weight*(b-a)/2
    def at(r):
        L,U=1/(g*r),1/r
        start=max(L,1-U) # enforce nonempty angular interval even at r>1
        cut=sorted({start,U,*[v for v in (.5,U-1) if start<v<U]})
        total=np.zeros(3)
        for lo,hi in zip(cut,cut[1:]):
            y,dy=panel(lo,hi,True)
            y=y[:,None]; dy=dy[:,None]
            # Work in t=x-y to avoid subtracting large near-equal squares at r→0.
            bot=np.maximum(0,1-2*y); top=np.minimum(1,U-y)
            t=(bot+top+(top-bot)*node)/2
            x=y+t
            a=(1-t*(2*y+t))/2
            D=(1/x**2+1/y**2)*2.25/cs**2
            A=a*(5.25+(1+y*y)*D)
            B=(a-1)*(5.25+(1+x*x)*D)
            C=(1-2*a)*(-5.25+(1-x*x-y*y)*D/2)
            W=dy*(top-bot)*weight/2*(y-a)*(y+a)/(x*y)**2
            W*=abs(2*r*clock(2*r*(x+y),g)/cs)**2*AS**2
            total += [np.sum(W*j) for j in (A*A+B*B,(A+B)**2/2,C*C/2)]
        return total*r/(6*cs**2)
    eps=1/g
    out=np.zeros((2,3))
    for side,shift,sign,left,right,log in [
            (0,0,1,0,eps,False),(0,0,1,eps,.5,True),
            (0,1,-1,eps,.5,True),(0,1,-1,0,eps,False),
            (1,1,1,0,eps,False),(1,1,1,eps,1,True)]:
        z,dz=panel(left,right,log)
        out[side]+=sum(dw*at(shift+sign*v) for v,dw in zip(z,dz))
    return out


if __name__=="__main__":
    from pathlib import Path
    data=json.loads(Path(__file__).with_name("energy-results.json").read_text())
    out=[]
    for case in data["cases"]:
        measured=evaluate(data["g"],case["cs"])
        ref=np.array([case["below"],case["above"]])
        error=float(np.max(abs(measured/ref-1)))
        assert error<.001,error
        out.append(dict(cs=case["cs"],below=measured[0].tolist(),above=measured[1].tolist(),max_relative_difference=error))
    from scipy.optimize import brentq
    coefficients=np.array(data["coefficients"])[:,2,:].sum(axis=0)
    def energy(cs):
        return coefficients @ cs**(-np.array([4.,6.,8.]))
    root=brentq(lambda cs:energy(cs)-1,.002,.1,xtol=1e-15)
    direct=float(evaluate(data["g"],root)[:,2].sum())
    assert abs(direct-1)<1e-7
    print(json.dumps(dict(cases=out,corrected_coefficients=coefficients.tolist(),
                         unit_energy_cs=root,direct_at_root=direct),indent=2))
