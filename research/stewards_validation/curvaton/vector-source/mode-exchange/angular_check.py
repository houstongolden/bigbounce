"""Independent integration using the printed (s,t) measure and both signs of s."""
from math import sqrt
import json
from pathlib import Path
import numpy as np
from exchange import quadrature, spectra, time_integral, SCALAR_POWER

def full_domain(r,g,n):
    lower=sqrt(2)/(g*r)
    upper=sqrt(2)/r
    edge=1/sqrt(2)
    start=max(edge,lower)
    changes=(lower+edge,upper-edge,(upper+lower)/2)
    breaks=sorted({start,upper,*(v for v in changes if start<v<upper)})
    nodes,weights=quadrature(n)
    acc=np.zeros(2)
    for left,right in zip(breaks,breaks[1:]):
        t=left+(right-left)*(nodes[:,None]+1)/2
        limit=np.minimum(edge,np.minimum(t-lower,upper-t))
        s=limit*nodes
        f=time_integral((t-s)/sqrt(2),(t+s)/sqrt(2),r,g)
        weight=(right-left)*weights[:,None]*weights*limit/2
        geom=(1-2*s*s)*(2*t*t-1)/(4*(t*t-s*s)**2)
        for index,shift in enumerate((1,0)):
            acc[index]+=np.sum(weight*geom*(shift+2*s*t)**2*abs(f)**2)
    return acc*SCALAR_POWER**2

if __name__=='__main__':
    out=[]
    for r,g in [(.1,32),(.3,32),(1.,128)]:
        observed=full_domain(r,g,256)
        target=spectra(r,g,256)
        error=float(max(abs(observed/target-1)))
        assert error<2e-7, (r,g,error)
        out.append(dict(r=r,g=g,relative_error=error,full_s_t=observed.tolist()))
    Path(__file__).with_name('angular.json').write_text(json.dumps(out,indent=2)+'\n')
