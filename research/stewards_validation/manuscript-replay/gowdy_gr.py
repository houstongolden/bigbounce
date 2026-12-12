"""Independent exact Einstein-scalar standing wave projected to cubic order."""
import sys
from pathlib import Path
from math import sqrt,exp,log
from scipy.integrate import quad, solve_ivp
from scipy.special import jv,yv
import numpy as np
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
from tensor_feedback import feedback_equations_for_material

if not __debug__:
    raise RuntimeError("enable assertions")

def case(n,k,b,sign):
    c=sign*sqrt(2*n+.5)
    def material(phi):
        t=exp(phi/c)
        scale=sign*t**(-n)
        p=scale/(2*t)
        ell=2*n*p
        H=(2*p+ell)/3
        y=c*scale/t
        X=y*y/2
        V=t**(1+n)
        return (H,y,V,(p,X,p+ell,ell-p,1.,1.,scale**2,V),
                (p,ell,0.,X,0.,0.,1.,1.,X),0.)
    rhs,local=feedback_equations_for_material(material,1.,1.,k)
    def wave(t):
        return jv(0,k*t)+b*yv(0,k*t),-k*(jv(1,k*t)+b*yv(1,k*t))
    def Wprime(t):
        A,At=wave(t)
        return t*(At**2+(k*A)**2)/2
    def exact(t):
        A,At=wave(t)
        scale=sign*t**(-n)
        p=scale/(2*t)
        v=scale*At
        V=t**(n+1)
        W=.17+quad(Wprime,1,t,epsabs=2e-13,epsrel=2e-13)[0]
        dW=scale*Wprime(t)
        L=t*A*At/2
        dL=scale*t*(At**2-(k*A)**2)/2
        u=(1+2*n)*p*L-dL
        return (np.array([A,V*v,W,W,-dW,dW,0,V*u,0,0,A*L/4,-V*v*L/4,
                          -A*L/4,-3*V*v*L/4]),np.array([W,L,-dL]))
    times=np.geomspace(.72,2.4,41)[::sign]
    fields=c*np.log(times)
    worst=np.zeros(3)
    # Omitting the moving-coordinate shift gives the wrong third-mode rate.
    x0,con=exact(times[0])
    derivative=rhs(fields[0],x0)
    y0=material(fields[0])[1]
    omitted=derivative[12]-con[2]*x0[0]/(4*y0)
    v0=x0[1]/times[0]**(n+1)
    true_rate=(-v0*con[1]+x0[0]*con[2])/(4*y0)
    assert abs(true_rate-derivative[12])<1e-12
    assert abs(omitted-true_rate)>1e-6
    for method in ('DOP853','Radau'):
        out=solve_ivp(rhs,(fields[0],fields[-1]),exact(times[0])[0],t_eval=fields,
                      rtol=2e-12,atol=2e-14,method=method)
        assert out.success
        for t,phi,x in zip(times,fields,out.y.T,strict=True):
            expected,constraints=exact(t)
            *_,mean,second,_,_,_=local(phi,x)
            errors=[max(abs(x-expected)),max(abs(np.r_[mean[2],second[1:]]-constraints)),
                    abs(9*x[12]+2*x[0]*x[6]-9*expected[12])]
            worst=np.maximum(worst,errors)
    print(n,k,b,sign,"max state, constraints, R3",*worst,flush=True)
    assert max(worst)<1e-8

for n in (-.125,.5,1.25):
    for k,b in ((1.,0.),(3.,-.35)):
        for sign in (1,-1):
            case(n,k,b,sign)
