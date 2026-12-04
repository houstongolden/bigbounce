"""Continue the published branch to its first low-density H=0, without a dust extrapolation."""
import json
from math import acosh, cosh, exp, pi, sinh, sqrt, tanh
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import expit

gamma=.2375
lam=sqrt(4*sqrt(3)*pi*gamma)
rc=3/(8*pi*gamma**2*lam**2)
eps=.0029
f=2.1e-15
A=sqrt(6*pi*(1-eps))
k=5.437100977647855e-29  # Released notebook In[427] numeric pivot.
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
def trace(tol,anchor):
    psi=acosh(sqrt((1-eps)*(1+f)/(2*f)))/A
    U,V,*_=potentials(0,psi)
    initial=[0,psi,sqrt(2*(rc-U-V)),0,0,pi/2]
    def quantities(z,y,chart):
        g=cosh(z);u=y[2:4]
        U,V,grad,hess=potentials(*y[:2])
        kinetic=(u@u)/2
        potential=g*g*(U+V)
        density=kinetic+potential
        if chart=="matter":
            sg=sqrt(density/rc);c=-sqrt(1-(sg/g)**2)
        else:
            delta=y[5]/g;sg=g*np.sin(delta);c=-np.cos(delta)
        h=sg*c/(gamma*lam)
        return g,u,g*g*grad,g*g*hess,kinetic,potential,density,sg,c,h,g*g*(abs(U)+abs(V))
    def integrate(span, y0,chart,events=None):
        def rhs(z,y):
            g,u,grad,_,_,_,_,sg,c,h,_=quantities(z,y,chart)
            dy=[*u,*(u*(tanh(z)-3*h)-grad),h]
            if chart!="matter":dy.append(tanh(z)*y[5]+4*pi*gamma*lam*(u@u))
            return dy
        s=solve_ivp(rhs,span,y0,method="DOP853",rtol=tol,atol=tol*.0005,max_step=.04,dense_output=True,events=events)
        assert s.success,s.message
        return s
    central=integrate((0,-.05),initial,"angle")
    za=-np.arcsinh(anchor)
    matter=integrate((-.05,za),central.y[:5,-1],"matter")
    y= matter.y[:,-1]
    g,*_,sg,c,h,_=quantities(za,y,"matter")
    y0=[*y,g*np.arcsin(sg/g)]
    def zero(z,y):return y[5]
    zero.terminal=True
    signed=integrate((za,-np.arcsinh(1e21)),y0,"angle",zero)
    assert len(signed.t_events[0])==1
    root=signed.t_events[0][0]; tturn=sinh(root)
    def quantities_at(z):
        chart="matter" if z>za else "angle"
        y=(matter if z>za else signed).sol(z)
        return y,quantities(z,y,chart)
    def frequency(z):
        y,(g,u,grad,hess,kin,pot,dens,sg,c,h,_) = quantities_at(z)
        m=np.outer(u,u);v2=u@u
        mass=24*pi*m-np.array([[18,9],[9,18]])*m*v2*(4*pi*gamma*lam/(3*sg))**2
        mass+=8*pi*gamma*lam*c/sg*(np.outer(u,grad)+np.outer(grad,u))+np.diag(hess)
        kr=k*g*exp(-y[4])
        hdot=-4*pi*v2*(1-2*(sg/g)**2)
        eig,vec=np.linalg.eigh(mass+np.eye(2)*(kr**2-2*h*h-hdot))
        return eig/kr**2,vec,kr,mass[0,1]/kr**2
    def check(t):
        z=np.arcsinh(t);y,(g,u,grad,hess,kin,pot,dens,sg,c,h,absV)=quantities_at(z)
        eig,vec,kr,mix=frequency(z)
        dz=min(1e-5,(z-root)/10)
        lo,vlo,*_=frequency(z-dz);hi,vhi,*_=frequency(z+dz)
        # Absolute-frequency drift serves only as a rate diagnostic for imaginary eigenfrequencies.
        E=np.sqrt(abs(eig));deriv=(np.sqrt(abs(hi))-np.sqrt(abs(lo)))/(2*dz)
        rotating=np.linalg.norm(np.outer(vhi[:,0],vhi[:,0])-np.outer(vlo[:,0],vlo[:,0]))/(2*dz*sqrt(2))
        return dict(t=t,k_over_aH=kr/abs(h),k_over_a_sqrt_abs_Hdot=kr/sqrt(4*pi*(u@u)*abs(1-2*(sg/g)**2)),w=(kin-pot)/dens if dens else None,
            cancellation=(kin+absV)/max(abs(dens),1e-300),matter_minus_gravity_over_abs_energies=(dens-rc*sg**2)/(kin+absV),
            omega2_over_k2=eig.tolist(),offdiag_over_k2=mix,abs_frequency_slew=(abs(deriv)/(kr*E**2)).tolist(),
            basis_rotation_per_k_eta=rotating/kr)
    times=[-1e12,-1e14,-1e16,-1e17,-1e18]+[tturn*(1-v) for v in (1e-1,1e-2,1e-3,1e-4,1e-5)]
    y,(g,u,grad,hess,kin,pot,dens,sg,c,h,absV)=quantities_at(root)
    grid=np.unique(np.concatenate([np.linspace(-np.arcsinh(1e12),root+1e-5,701),
                                   root+np.geomspace(1e-5,.1,101)]))
    scanned=[check(sinh(z)) for z in grid]
    scan=dict(samples=len(scanned),both_positive=sum(min(p["omega2_over_k2"])>0 for p in scanned),
              max_larger_eigenvalue_over_k2=max(max(p["omega2_over_k2"]) for p in scanned),
              max_k_over_curvature_scale=max(min(p["k_over_aH"],p["k_over_a_sqrt_abs_Hdot"]) for p in scanned))
    return dict(scan=scan,pivot_over_curvature_at_turn=(k/exp(y[4]))/sqrt(4*pi*(u@u)/g**2),tol=tol,anchor=anchor,t_turn=tturn,a_turn=exp(y[4]),kinetic_turn=kin/g**2,potential_turn=pot/g**2,
                Hdot_turn=-4*pi*(u@u)/g**2,scaled_constraint_turn=dens/(kin+absV),field_velocity=(u/g).tolist(),
                points=[check(t) for t in times if t>tturn])
if __name__=='__main__':
    runs=[trace(tol,an) for tol,an in [(1e-10,1e17),(1e-12,1e17),(1e-12,1e18),(1e-12,1e16)]]
    reference=runs[2]
    for result in runs:
        assert abs(result["t_turn"]/reference["t_turn"]-1) < 2e-9
        assert abs(result["scaled_constraint_turn"]) < 2e-10
        assert result["Hdot_turn"] < 0 and result["scan"]["both_positive"] == 0
        assert result["scan"]["max_k_over_curvature_scale"] < 1e-19
    print(json.dumps(runs,indent=2))
