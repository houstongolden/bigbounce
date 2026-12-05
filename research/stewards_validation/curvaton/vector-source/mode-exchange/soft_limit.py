"""Polar-coordinate check of the infrared logarithm from the Eq. 114 tensor."""
import json
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.special import roots_legendre, sici
from exchange import SCALAR_POWER

def power(r, g, cs, n):
    # Independent Eq. 114 contraction in |p|/k=y and mu=khat.phat.
    nodes,weights=roots_legendre(n)
    M=1/r
    low=max(1/(r*g),1-M)
    cuts=sorted({low,M,*(v for v in (0.5,M-1) if low<v<M)})
    result=0.
    for left,right in zip(cuts,cuts[1:]):
        span=np.log(right/left)
        y=left*np.exp((1+nodes[:,None])*span/2)
        lo=np.maximum(-1,((1-M)*(1+M)+y*y)/(2*y))
        hi=np.minimum(1,1/(2*y))
        mu=lo+(hi-lo)*(1+nodes)/2
        x2=(y-mu)**2+(1-mu)*(1+mu)
        x=np.sqrt(x2)
        # d = p.q/k^2; expression avoids subtracting nearby squared lengths.
        d=y*(mu-y)
        summed=(2*y*mu-1)*(21/4-9*d*(1/y**2+1/x2)/(4*cs**2))
        w=2*r*(x+y)
        si0,ci0=sici(w)
        sig,cig=sici(w*g)
        clock=np.exp(1j*w)-np.exp(1j*w*g)/g+1j*w*((cig-ci0)+1j*(sig-si0))
        jac=y*y*span*weights[:,None]*(hi-lo)*weights/(4*x)
        result+=np.sum(jac*(1-mu*mu)/x2*summed**2/2*abs(2*r*clock/cs)**2)
    return result*SCALAR_POWER**2

def coefficient(r,cs):
    if r>1:return 0.
    t=sum(z*quad(lambda u:1/u**2,1,np.inf,weight=kind,wvar=2*r,
                 epsabs=1e-12,limlst=150)[0] for z,kind in [(1,'cos'),(1j,'sin')])
    angular=(27/40) if r<1 else (27/80)
    return SCALAR_POWER**2*angular/cs**4*abs(2*r*t/cs)**2

if __name__=='__main__':
    rows=[]
    for r,cs in [(.1,1),(.3,1),(1.,1),(1.2,1),(.3,.1)]:
        expected=coefficient(r,cs)
        values={g:power(r,g,cs,200) for g in (1000,10000,100000,1000000)}
        slopes=[(values[10*g]-values[g])/np.log(10) for g in (1000,10000,100000)]
        relative=slopes[-1]/expected-1 if expected else None
        if expected:assert abs(relative)<.0003
        else:assert abs(slopes[-1])<1e-8*values[1000000]
        ref=power(r,1000000,cs,320)
        assert abs(ref/values[1000000]-1)<1e-6
        rows.append(dict(r=r,cs=cs,log_coefficient=expected,finite_decade_slopes=slopes,
                         last_relative_error=relative,powers=values,
                         refinement_at_million=abs(ref/values[1000000]-1)))
    Path(__file__).with_name('soft-limit.json').write_text(json.dumps(rows,indent=2)+'\n')
    for row in rows:print(row['r'],row['cs'],row['log_coefficient'],row['last_relative_error'])
