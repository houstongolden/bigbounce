"""Axial root stress tests with the field velocity solved from the constraint."""
import math,re
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
if not __debug__: raise RuntimeError("enable assertions")

def profile(q,n,l,r):
    a,b=math.exp(l*q),math.exp(r*q)
    return n/(a+b),-n*(l*a+r*b)/(a+b)**2
def matter(q):
    return (*profile(q,2.2,-math.sqrt(200),math.sqrt(50)),
            *profile(q,-2e-8,-math.sqrt(20),100*math.sqrt(20)))
left,right=[brentq(lambda q:matter(q)[0]-1,*ab,xtol=1e-16)
            for ab in [(-.12,0),(0,.16)]]

def point(q,H,s,y=None):
    g,gp,V,Vp=matter(q)
    b=1-g
    if y is None:
        # Large X root without braiding, followed by Newton updates at fixed H,s.
        source=3*(H*H-s*s)-V
        disc=math.sqrt(b*b+60*source)
        X=(disc-b)/30 if b<0 else 2*source/(disc+b)
        y=math.sqrt(2*X)
        for _ in range(4):
            X=y*y/2
            drho=y*(b+30*X+.027*H*y)
            assert drho>0
            y-=(X*(b+15*X)+.009*H*y**3-source)/drho
    X=y*y/2
    assert y>0
    rho=X*(b+15*X)+.009*H*y**3+V
    err=(3*H*H-rho-3*s*s)/(3*H*H+abs(rho)+3*s*s+abs(b)*X+15*X**2+abs(.009*H*y**3)+abs(V))
    ray=X*(b+5*X)-V+3*(H*H+s*s)
    den=b+30*X+.018*H*y+.000054*X**2
    dy=(.009*X*ray+gp*X-Vp-3*H*y*(b+10*X+.009*H*y))/den
    dh=.003*X*dy-ray/2
    return y,dh,dy,X*den,err

def background(seed,tol,project=True):
    def ode(q,x):
        h,s=x[:2]
        y,dh,dy,*_=point(q,*x)
        return np.array(
            [dh,-3*h*s]+([] if project else [dy]))/y
    init=[0.,seed]+([] if project else [point(0,0,seed)[0]])
    def solve(q):
        res=solve_ivp(ode,(0,q),init,rtol=tol,atol=tol*np.array([1e-6,1e-8]+([] if project else [1e-6])),
                      method='DOP853',dense_output=True)
        assert res.success
        return res.sol
    branches=[solve(left),solve(right)]
    def at(q):
        x=branches[int(q>=0)](q)
        return *x[:2],*point(q,*x)
    return at

def calibrate(target):
    def residual(seed):
        H,s,*_=background(seed,2e-13)(left)
        return (s/H)**2-target/(1+target)
    scale=math.sqrt(target/.01)
    return brentq(residual,1e-6*scale,2.5e-6*scale,xtol=1e-22)

def roots(bg,tol,scale=1.):
    H0=bg(left)[0]
    f2=np.repeat([300.,0.],3)
    f3=np.repeat([6e5,2e6],3)
    kinetic=np.tile([0,1,0],2)
    elapsed=np.tile([1,0,0],2)
    def response(r):
        def coeff(q,k):
            h,s,y,dh,dy,C,_=bg(q)
            X=y*y/2
            b=.003*y**3
            D=h-s-b/2
            F=1+X**2*(f2+f3*X)
            G=1-X**2*(3*f2+5*f3*X)
            L=9*s*s+G*k
            return h,s,y,dh,dy,C,b,D,F,L
        k=(H0*r)**2
        h,s,y,dh,dy,C,b,D,F,L=coeff(left,k)
        B=1.5*b-kinetic*(3*dh-k)*y/dy
        P=B*L/(C+B*D)
        def ode(q,w):
            k,Z,P,T=w.reshape(4,6)
            h,s,y,dh,dy,C,b,D,F,L=coeff(q,k)
            alpha=(D*P-L*Z)/C
            return np.array([-2*(h+2*s)*k,3*s*Z+D*alpha,
                             (F*k-27*s*s)*Z+L*alpha-3*(s+h)*P,-alpha]).ravel()/y
        w=np.r_[k,np.ones(6),P,np.zeros(6)]
        for start,stop in [(left,0),(0,right)]:
            out=solve_ivp(ode,(start,stop),w,rtol=tol,atol=tol*scale*np.repeat([1e-13,1e-4,1e-17,1e-12],6),method='DOP853')
            assert out.success
            w=out.y[:,-1]
        k,Z,P,T=w.reshape(4,6)
        h,s,y,dh,dy,C,b,D,F,L=coeff(right,k)
        alpha=(D*P-L*Z)/C
        return -P-1.5*b*alpha+(3*dh-k)*(kinetic*y/dy*alpha+elapsed*T)
    x0=np.full(6,.08*scale)
    x1=np.full(6,.28*scale)
    a=response(np.sqrt(x0))
    b=response(np.sqrt(x1))
    assert np.all(a*b<0)
    for _ in range(6):
        x=x1-b*(x1-x0)/(b-a)
        c=response(np.sqrt(x))
        if np.max(abs(c))<1e-22*scale: break
        x0,x1,a,b=x1,x,b,c
    assert np.max(abs(c))<1e-21*scale
    return np.sqrt(x)
def trial(name,seed,tol,project=True):
    bg=background(seed,tol,project)
    e=max(abs(bg(q)[-1]) for q in np.linspace(left,right,2001))
    h,s,*_=bg(left)
    r=roots(bg,2e-12)
    print(name,seed,tol,'fraction',s*s/(h*h-s*s),'residual',e,'roots',*r,flush=True)
    return r
if __name__=='__main__':
    seed=calibrate(.01)
    print('endpoints',left,right,'calibrated',seed)
    ref=trial('constraint',seed,2e-13)
    log=Path(__file__).resolve().parent.parent/'axial-expansion-bracket'/'mpfr-output.txt'
    if not log.is_file(): log=Path(__file__).resolve().with_name('mpfr-output.txt')
    bounds=np.array([(float(a),float(b)) for a,b in re.findall(r'^r \[([^,]+), ([^\]]+)\]',log.read_text(),re.M)])
    assert bounds.shape==(6,2) and np.all((bounds[:,0]<ref)&(ref<bounds[:,1]))
    for tol in [2e-8,2e-10,2e-12,2e-13]:
        value=trial('evolved',seed,tol,False)
        print('max root shift',np.max(abs(value-ref)))
        if tol<=2e-12: assert np.max(abs(value-ref))<2e-9
    for f in [.009,.0099,.0101,.011]:
        r=trial('recalibrated',calibrate(f),2e-13)
        assert np.all(np.diff(r.reshape(2,3),axis=1)>0)
        assert np.all((r-ref)*(f-.01)>0)
