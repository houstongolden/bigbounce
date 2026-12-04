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

def run(tol, mixed_magnitude=9.):
    f=2.1e-15; psi=acosh(sqrt((1-epsilon)*(1+f)/(2*f)))/B
    # State: fields, velocities times this segment's duration, log scale factor,
    # polymer angle (only evolved on the first short segment).
    edges=[0.,.02,.2,1.]+[10.**j for j in range(1,13)]
    segments={}
    for sign in (-1,1):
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
    _,_,s,c=segments[-1][-1]; v=s(1);vel,_,_,_,_,H,rho=c(v)
    w=vel@vel/rho-1; mu=1.5*(1-w)/(1+3*w);a=exp(v[4])
    L=3/((1+3*w)*sqrt(6*pi*rho)*a);z=k*L
    # Differentiation via recurrence, not finite difference. Retain both real basis solutions.
    h=hankel1(mu,z);dh=(hankel1(mu-1,z)-hankel1(mu+1,z))/2
    q=sqrt(pi*L)*h/(2*a); speed=(-.5/L-k*dh/h)/a-H
    # Independently propagate rotated, normalized Bunch-Davies columns.
    basis=np.array([[1,1],[-1,1]],dtype=float)/sqrt(2)
    imag_scale=-1.e12/(2*a**3*abs(q)**2)  # exact Hankel Wronskian, positive-frequency state
    Q=np.column_stack((basis,np.zeros_like(basis)))
    dQ=np.column_stack((speed.real*basis,basis/1.e12))
    for sign in [-1,1]:
        seq=segments[sign][::-1] if sign==-1 else segments[sign]
        for lo,span,interp,coef in seq:
            def perturb(t,v):
                y=interp(t);vel,du,ddu,sn,cs,H,rho=coef(y); a=exp(y[4])
                scale=-4*pi*g*lam*cs/(3*sn)
                sq=(4*pi*g*lam/(3*sn))**2
                mat=np.empty((2,2)); kinetic=vel@vel
                for j in range(2):
                    for l in range(2):
                        mat[j,l]=vel[j]*vel[l]*(24*pi-(18 if j==l else mixed_magnitude)*kinetic*sq)
                        mat[j,l]-=6*scale*(vel[j]*du[l]+vel[l]*du[j])
                    mat[j,j]+=ddu[j]+(k/a)**2
                X,Y=v.reshape(2,2,4)
                return np.stack((Y,-3*span*H*Y-span**2*mat@X)).ravel()
            initial=np.stack((Q,span*dQ)).ravel()
            so=solve_ivp(perturb,(1,0) if sign==-1 else (0,1),initial,method='DOP853',rtol=tol,atol=tol*.001)
            assert so.success
            Q,dQ=so.y[:,-1].reshape(2,2,4);dQ=dQ/span
    _,_,s,c=segments[1][-1];vel,_,_,_,_,H,_=c(s(1))
    transfers=k**1.5/(sqrt(2)*pi)*abs(q)*H*(vel@Q)/(vel@vel)
    rotated=transfers[:2]+1j*imag_scale*transfers[2:]
    comp=rotated@basis.T
    cross=comp[0]*comp[1].conj()
    return dict(ti=-1e12,tf=1e12,k=k,w_i=w,kL=z,mu=mu,dimensionless_R=[[v.real,v.imag] for v in comp],
                phi=abs(comp[0])**2,psi=abs(comp[1])**2,coherent=abs(sum(comp))**2,
                independent=sum(abs(rotated)**2),cross_re=cross.real,cross_im=cross.imag,
                phase_absolute_bound=sum(abs(comp.imag/comp.real)),relative_phase=atan2(cross.imag,cross.real),rotated_powers=list(abs(rotated)**2))
if __name__=='__main__':
    print(json.dumps([run(v) for v in [2e-10,2e-11]],indent=2))
