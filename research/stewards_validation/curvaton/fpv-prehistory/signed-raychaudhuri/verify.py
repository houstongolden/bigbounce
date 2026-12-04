"""FPV v1 in local linear cosmic-time charts; no imports from the baseline implementation."""
from math import pi,sqrt,exp,log,atan2,cosh,acosh,tanh
import json
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import hankel1,hankel2

g=.2375
lam=sqrt(4*sqrt(3)*pi*g)
rhoC=3/(8*pi*(g*lam)**2)
epsilon=.0029
B=sqrt(6*pi*(1-epsilon))
k=5.437100977647855e-29

def potentials(x,y):
    # Weighted slopes of the two exponentials in the inverse ekpyrotic well.
    ex=np.array([-30*x,150*x]); ex0=max(ex)
    frac=np.exp(ex-ex0); denom=sum(frac); frac/=denom
    u=-1.5*exp(-ex0)/denom
    a=np.dot(frac,[-30.,150.])
    b=np.dot(frac,[900.,22500.])
    v=.5*rhoC*(1-epsilon)/cosh(B*y)**2; s=tanh(B*y)
    return u+v,np.array([-a*u,-2*B*s*v]),np.array([(2*a*a-b)*u,2*B**2*(3*s*s-1)*v])

def run(tol,anchor):
    f=2.1e-15; psi=acosh(sqrt((1-epsilon)*(1+f)/(2*f)))/B
    # State: fields, velocities times this segment's duration, log scale factor,
    # polymer angle (only evolved on the first short segment).
    edges=[0.,.02,.2,1.]+[10.**j for j in range(1,anchor+1)]
    segments={}
    for sign in (-1,):
        fields=np.array([0,psi,sqrt(2*(rhoC-potentials(0,psi)[0])),0,0,pi/2])
        pieces=[]
        for i,(a,b) in enumerate(zip(edges,edges[1:])):
            lo=sign*a; span=sign*(b-a)
            def quantities(v,span=span,i=i,sign=sign):
                x,y=v[:2]; vel=v[2:4]/span
                U,slope,hess=potentials(x,y);rho=vel@vel/2+U
                sn,cs=(np.sin(v[5]),np.cos(v[5])) if i==0 else (sqrt(rho/rhoC),sign*sqrt(max(0.,1-rho/rhoC)))
                return vel,slope,hess,sn,cs,sn*cs/(g*lam),rho
            def rhs(t,v):
                vel,slope,_,_,_,H,_=quantities(v)
                return np.r_[v[2:4],-3*span*H*v[2:4]-span**2*slope,span*H,-4*pi*g*lam*span*(vel@vel) if i==0 else 0.]
            fields[2:4]*=span
            sol=solve_ivp(rhs,(0,1),fields,method='DOP853',rtol=tol,atol=tol*.001,dense_output=True)
            assert sol.success
            pieces.append((lo,span,sol.sol,quantities))
            fields=sol.y[:,-1].copy(); fields[2:4]/=span
        segments[sign]=pieces
    # Reset the H constraint once on the dilute contracting branch. Then
    # independently integrate Raychaudhuri and both KG equations across H=0.
    from scipy.optimize import brentq
    T=1e18
    _,span,interp,coef=pieces[-1]
    y=interp(1.);vel,_,_,_,_,H,_=coef(y)
    state=np.r_[y[:2],T*vel,y[4],T*H]
    def ray(z,u):
        dq=u[2:4]
        V,dV,_=potentials(*u[:2]);rho=(dq@dq)/(2*T*T)+V
        return np.r_[dq,-3*u[5]*dq-T*T*dV,u[5],-4*pi*(dq@dq)*(1-2*rho/rhoC)]
    sol=solve_ivp(ray,(-10.**anchor/T,-2.09),state,method='DOP853',
                  atol=tol*.001,rtol=tol,dense_output=True)
    assert sol.success
    root=brentq(lambda z: sol.sol(z)[5],-2.09,-1.99,xtol=1e-15)
    points=[]
    for fraction in (1.001,1.,.999):
        z=root*fraction; u=sol.sol(z); H=u[5]/T; a=exp(u[4])
        K=u[2:4]@u[2:4]/(2*T*T)
        V=potentials(*u[:2])[0]; Vpsi=.5*rhoC*(1-epsilon)/cosh(B*u[1])**2
        positive=K+Vpsi; rho=K+V
        grav=3*H**2/(8*pi)
        hd=ray(z,u)[5]/T**2
        points.append(dict(t=z*T,a=a,H=H,Hdot=hd,k_over_curvature=k/(a*sqrt(abs(hd))),
                           positive_energy=positive,rho_over_positive=rho/positive,
                           constraint_over_positive=(rho*(1-rho/rhoC)-grav)/positive))
    assert points[0]['H']>0>points[-1]['H']
    return dict(tolerance=tol,anchor=anchor,points=points)
if __name__=='__main__':
    print(json.dumps([run(t,a) for t,a in [(2e-10,17),(2e-12,17),(2e-12,18)]],indent=2))
