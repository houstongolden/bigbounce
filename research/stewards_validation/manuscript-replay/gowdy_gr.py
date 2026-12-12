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

def case(n,k,b,sign,amp=0.):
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
        # Uniform scalar slice t_areal=t*(1+eps^2*d*cos(2kz)).
        d=amp*jv(0,2*k*t)
        dt=-amp*2*k*jv(1,2*k*t)
        M=L+(n-c*c)*d
        dM=dL+(n-c*c)*scale*dt
        lapse=M+d+t*dt
        shift=-dM+4*k*k*scale*t*d
        u=shift-scale*dt/2+(1+2*n)*p*lapse
        offset=t*At*d/2
        tilt=sign*t*t*k*k*A*d/2
        return (np.array([A,V*v,W,W,-dW,dW,d/2,V*u,0,0,
                          offset+A*M/4,tilt-V*v*M/4,
                          offset-A*M/4,-3*tilt-3*V*v*M/4]),
                np.array([W,lapse,shift]))
    times=np.geomspace(.72,2.4,41)[::sign]
    fields=c*np.log(times)
    worst=np.zeros(3)
    # Omitting the moving-coordinate shift gives the wrong third-mode rate.
    x0,con=exact(times[0])
    derivative=rhs(fields[0],x0)
    y0=material(fields[0])[1]
    omitted=derivative[12]-con[2]*x0[0]/(4*y0)
    v0=x0[1]/times[0]**(n+1)
    t=times[0]
    d=2*x0[6]
    dt=-amp*2*k*jv(1,2*k*t)
    scale=sign*t**(-n)
    M=con[1]-d-t*dt
    dM=4*k*k*scale*t*d-con[2]
    true_rate=((t*v0*dt-scale*t*k*k*x0[0]*d)/2-(v0*M+x0[0]*dM)/4)/y0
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
                    abs(9*x[12]+2*x[0]*x[6]-9*expected[12]-2*expected[0]*expected[6])]
            worst=np.maximum(worst,errors)
    if amp: print("clock",amp,end=" ")
    print(n,k,b,sign,"max state, constraints, R3",*worst,flush=True)
    assert max(worst)<1e-8

for n in (-.125,.5,1.25):
    for k,b in ((1.,0.),(3.,-.35)):
        for sign in (1,-1):
            case(n,k,b,sign,float(sys.argv[2]) if len(sys.argv)>2 else 0.)
