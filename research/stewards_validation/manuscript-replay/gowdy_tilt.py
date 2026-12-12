"""Pull back the full metric to a level set of the scalar, then project."""
import numpy as np
from scipy.integrate import cumulative_simpson
from scipy.special import jv,yv
from math import pi

def measure(t,n,k,b,e,N,cross=True):
    c2=2*n+.5
    a=.23
    theta=np.linspace(0,2*pi,N+1)
    C=np.cos(2*theta)
    def wave(x):
        return jv(0,k*x)+b*yv(0,k*x),-k*(jv(1,k*x)+b*yv(1,k*x))
    def clock(x):
        return a*jv(0,2*k*x),-2*k*a*jv(1,2*k*x)
    x=np.full_like(theta,t)
    for _ in range(6):
        d,dx=clock(x)
        x-=(np.log(x/t)-e**2*d*C)/(1/x-e**2*dx*C)
    d,dx=clock(x)
    assert max(abs(np.log(x/t)-e**2*d*C))<1e-14
    xp=-2*e**2*d*np.sin(2*theta)/(1/x-e**2*dx*C)
    A,Ax=wave(x)
    # Primitive of x(f'^2+m^2 f^2)/2 by the Bessel equation.
    def W(f,fp,m):
        return (x*x*(fp*fp+m*m*f*f)+x*f*fp)/2
    lam=n*np.log(x)+e**2*(W(A,Ax,k)+x*A*Ax*C/2-cross*c2*d*C)
    lam+=e**4*c2/2*(W(d,dx,2*k)+x*d*dx*np.cos(4*theta)/2)
    length=np.exp(lam)*np.sqrt(1-(k*xp)**2)
    u=cumulative_simpson(length,x=theta,initial=0)
    slope=length*2*pi/u[-1]
    u*=2*pi/u[-1]
    Tu=e*(Ax*xp*np.cos(theta)-A*np.sin(theta))/slope
    # Integrate -(x T_u)_u / x against cos(3u) by parts.
    plain=2*np.mean((-3*Tu*np.sin(3*u)*slope)[:-1])/e**3
    area=2*np.mean((-Tu*xp/x*np.cos(3*u))[:-1])/e**3
    return np.array([plain,area])

for t,n,k,b in [(.72,-.125,1.,0.),(1.,.5,3.,-.35),(1.7,1.25,3.,-.35)]:
    A=jv(0,k*t)+b*yv(0,k*t)
    At=-k*(jv(1,k*t)+b*yv(1,k*t))
    d=.23*jv(0,2*k*t)
    M=t*A*At/2-(n+.5)*d
    target=np.array([9*(t*At*d/2-A*M/4),A*d])
    print('t n k b',t,n,k,b,'targets',*target)
    prev=None
    for e in (.16,.08,.04,.02):
        terms=measure(t,n,k,b,e,8192)
        assert max(abs(terms-measure(t,n,k,b,e,4096)))<1e-9
        if prev is not None:
            limit=(4*terms-prev)/3
            print(e,*terms,'extrapolated errors',*(limit-target))
        prev=terms
    assert max(abs(limit-target))<1e-6
    assert abs(limit[1])>1e-4
    wrong=measure(t,n,k,b,.02,8192,False)
    assert abs(wrong[0]-target[0])>1e-3
    print('cross term omitted',wrong[0]-target[0])
