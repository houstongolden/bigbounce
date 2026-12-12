"""Project the exact spatial Ricci difference at finite amplitude in proper phase."""
import numpy as np
from scipy.integrate import cumulative_simpson
from scipy.special import jv,yv
from math import pi

if not __debug__:
    raise RuntimeError("enable assertions")

def projection(A,L,e,N):
    theta=np.linspace(0,2*pi,N+1)
    h=e*e*L
    length=np.exp(h*np.cos(2*theta))
    u=cumulative_simpson(length,x=theta,initial=0)
    slope=length*(2*pi/u[-1])
    u*=2*pi/u[-1]
    # -(d/du)^2 [e A cos(theta)], u''/u' = -2 h sin(2 theta).
    ricci=e*A*(np.cos(theta)+2*h*np.sin(theta)*np.sin(2*theta))/slope**2
    return 2*np.mean((ricci*np.cos(3*u)*slope)[:-1])

for t,k,b in [(.72,1.,0.),(1.,3.,-.35),(1.7,3.,-.35)]:
    A=jv(0,k*t)+b*yv(0,k*t)
    L=-t*k*A*(jv(1,k*t)+b*yv(1,k*t))/2
    cubic=-9*A*L/4
    fifth=-9*A*L*L/16
    print("t k b",t,k,b,"cubic fifth",cubic,fifth)
    previous=None
    for e in (.4,.2,.1,.05):
        value=projection(A,L,e,16384)/e**3
        check=projection(A,L,e,8192)/e**3
        assert abs(value-check)<1e-10
        remainder=value-cubic-fifth*e**2
        if previous is not None:
            assert 12<abs(previous/remainder)<20
        previous=remainder
        print(e,value,"inferred fifth",(value-cubic)/e**2,"remainder",remainder)
