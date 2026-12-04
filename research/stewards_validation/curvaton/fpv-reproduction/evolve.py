"""One-k FPV validation. Natural units; z=asinh(t) and u=d(field)/dz."""
import json
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import expit, hankel1, h1vp
from math import pi, sqrt, cosh, sinh, tanh, exp, log, log1p, acosh

gamma=.2375
lam=sqrt(4*sqrt(3)*pi*gamma)
rc=3/(8*pi*gamma**2*lam**2)
eps=.0029
f=2.1e-15
A=sqrt(6*pi*(1-eps))
k=5.437100977647855e-29  # Released notebook In[427] numeric pivot.
Z=np.arcsinh(1e12)
def potentials(phi,psi):
    # U=-1.5 exp(30 phi)/(1+exp(180 phi)); use stable log-sum-exp.
    U=-1.5*exp(-np.logaddexp(-30*phi,150*phi))
    r=expit(180*phi)
    s=30-180*r
    U1=U*s
    U2=U*(s*s-180**2*r*(1-r))
    th=tanh(A*psi)
    V=rc*(1-eps)/2/cosh(A*psi)**2
    return U,V,np.array([U1,-2*A*th*V]),np.array([U2,2*A*A*V*(3*th**2-1)])
def run(tol, method="DOP853", chart=.01, k=k, samples=None, ti=-1e12):
    assert ti < 0
    zi=np.arcsinh(ti)
    opts=dict(method=method,rtol=tol,atol=tol*.002,max_step=.12)
    psi=acosh(sqrt((1-eps)*(1+f)/(2*f)))/A
    U,V,*_=potentials(0,psi)
    p=sqrt(2*(rc-U-V))
    def bg(z,y,central=False):
        g=cosh(z);u=y[2:4];vel=u/g
        U,V,grad,hess=potentials(*y[:2]);rho=vel@vel/2+U+V
        if central:
            s,c=np.sin(y[6]),np.cos(y[6])
        else:
            assert 0 < rho < rc, "Invalid outer-chart density"
            s=sqrt(rho/rc);c=np.sign(z)*sqrt(1-s*s)
        H=s*c/(gamma*lam)
        return u,vel,rho,s,c,H,grad,hess
    def rhs(z,y,central=False):
        g=cosh(z);u,vel,rho,s,c,H,grad,hess=bg(z,y,central)
        dy=[*u,*(u*(tanh(z)-3*H*g)-g*g*grad),g*H,g*exp(-y[4])]
        return dy+[-4*pi*gamma*lam*g*(vel@vel)] if central else dy
    def integrate(rhs,span,y0,**kw):
        sol=solve_ivp(rhs,span,y0,**opts,**kw)
        if not sol.success:raise RuntimeError(sol.message)
        return sol
    spans={}
    for side in [-1,1]:
        center=integrate(lambda z,y:rhs(z,y,True),(0,side*chart),[0,psi,p,0,0,0,pi/2],dense_output=True)
        outer=integrate(rhs,(side*chart,zi if side<0 else Z),center.y[:6,-1],dense_output=True)
        spans[side]=(center,outer)
    def state(z):
        center,outer=spans[-1 if z<0 else 1];central=abs(z)<chart
        y=(center if central else outer).sol(z)
        return y,bg(z,y,central)
    y,(u,vel,rho,s,c,H,grad,hess)=state(zi)
    w=(vel@vel)/rho-1
    mu=1.5*(1-w)/(1+3*w)
    a=exp(y[4])
    L=3/((1+3*w)*sqrt(6*pi*rho)*a)  # eta0 - etai, Eq. 43
    x=k*L
    v=sqrt(pi*L)/2*hankel1(mu,x)
    q=v/a
    qdot_over_q=(-.5/L-k*h1vp(mu,x)/hankel1(mu,x))/a-H
    # Normalize propagation by complex q to keep both columns O(1) initially.
    # Also carry a separately integrated simultaneous seed as a linearity control.
    seeds=np.array([[1.,0.,1.],[0.,1.,1.]],dtype=complex)
    def mode(z,Y):
        y,(_,vel,rho,s,c,H,grad,hess)=state(z);g=cosh(z)
        m=np.outer(vel,vel)
        inv=-4*pi*gamma*lam*c/(3*s)
        inv2=(4*pi*gamma*lam/(3*s))**2
        mass=24*pi*m-(np.array([[18,9],[9,18]])*m)*(vel@vel)*inv2-6*inv*(np.outer(vel,grad)+np.outer(grad,vel))+np.diag(hess)
        Q,D=Y.reshape(2,2,3)
        return np.array([D,(tanh(z)-3*H*g)*D-g*g*((k*exp(-y[4]))**2*Q+mass@Q)]).ravel()
    sol=integrate(mode,(zi,Z),np.array([seeds,cosh(zi)*qdot_over_q*seeds]).ravel(), dense_output=True)
    if samples is not None:
        for point in samples:
            z=np.arcsinh(point["t"])
            _,(_,v,_,_,_,h,_,_)=state(z)
            fields=sol.sol(z)[:6].reshape(2,3)[:,2]*q
            curve={"phi":fields[0], "psi":fields[1], "curvature":h*(v@fields)/(v@v),
                   "entropy":h*(v[0]*fields[1]-v[1]*fields[0])/(v@v)}
            background_curves={"H":h,"vphi":v[0],"vpsi":v[1],"abs_vpsi":abs(v[1])}
            label=point["field"]
            observed=(background_curves[label] if label in background_curves else
                      k**3/(2*pi*pi)*abs(curve[label])**2)
            point["relative_difference"]=float(observed/point["saved"]-1)
    def equality(z):
        y,(_,v,*_)=state(z)
        U,V,*_=potentials(*y[:2])
        return .5*(v[0]**2-v[1]**2)+U-V
    z_eq=brentq(equality, np.arcsinh(1e6), np.arcsinh(1e7))
    _,(_,ve,_,_,_,he,_,_)=state(z_eq)
    eq_R=he*(ve @ (sol.sol(z_eq)[:6].reshape(2,3)[:,2]*q))/(ve@ve)
    eq_power=float(k**3/(2*pi*pi)*abs(eq_R)**2)
    Q=sol.y[:6,-1].reshape(2,3)*q
    _,(_,vf,_,_,_,hf,_,_)=state(Z)
    R=hf*(vf@Q)/(vf@vf)
    power=k**3/(2*pi*pi)*abs(R)**2
    return dict(k=k, equality_t=sinh(z_eq),equality_power=eq_power,ti=ti, k_eta_eff=x, initial_a=a, initial_density=rho, initial_q_power=k**3/(2*pi*pi)*abs(q)**2, method=method, chart=chart, tolerance=tol,psi_B=psi,p_phi_B=p,w_i=w,eta0=y[5]+L,
                simultaneous=power[2],phi_column=power[0],psi_column=power[1],
                independent=sum(power[:2]),relative_linearity=abs(R[2]-R[:2].sum())/abs(R[2]))
if __name__=="__main__":
    runs=[run(tol) for tol in [3e-9,3e-10,3e-11]]
    runs.append(run(3e-11, method="RK45", chart=.04))
    ref=runs[-2]
    for r in runs:
        assert max(abs(r[k]/ref[k]-1) for k in ("simultaneous","independent")) < 2e-6
        assert r["relative_linearity"] < 1e-10
    print(json.dumps(dict(k=k, published_notebook=2.1184655376079553e-9, runs=runs),indent=2))
