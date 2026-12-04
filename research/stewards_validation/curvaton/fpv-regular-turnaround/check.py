"""Classical two-field local benchmark on the dilute FPV turnaround branch."""
import importlib.util
import json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

base=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location("fpv_history",base/"fpv-prehistory/turnaround.py")
fpv=importlib.util.module_from_spec(spec)
spec.loader.exec_module(fpv)
pi=np.pi
T=1e18
def calc(tol):
    opts=dict(method="DOP853",rtol=tol,atol=tol*.001,dense_output=True)
    def integrate(func,span,y,step):
        sol=solve_ivp(func,span,y,max_step=step,**opts)
        assert sol.success,sol.message
        return sol
    def past(z,y,angle=False):
        scale=np.cosh(z);u=y[2:4];v=u/scale
        U,V,G,_=fpv.potentials(*y[:2])
        if angle: s,c=np.sin(y[5]),np.cos(y[5])
        else:
            s=np.sqrt((v@v/2+U+V)/fpv.rc);c=-np.sqrt(1-s*s)
        H=s*c/(fpv.gamma*fpv.lam)
        deriv=[*u,*(u*(np.tanh(z)-3*H*scale)-scale**2*G),H*scale]
        return deriv+[-4*pi*fpv.gamma*fpv.lam*scale*(v@v)] if angle else deriv
    psi=np.arccosh(np.sqrt((1-fpv.eps)*(1+fpv.f)/(2*fpv.f)))/fpv.A
    U,V,*_=fpv.potentials(0,psi)
    ic=[0,psi,np.sqrt(2*(fpv.rc-U-V)),0,0,pi/2]
    c=integrate(lambda z,y:past(z,y,True),(0,-.05),ic,.025)
    za=-np.arcsinh(1e18)
    e=integrate(past,(-.05,za),c.y[:5,-1],.06)
    x=e.y[:,-1].copy()
    x[2:4]*=T/np.cosh(za)
    U,V,*_=fpv.potentials(*x[:2])
    H=-np.sqrt(8*pi/3*(x[2:4]@x[2:4]/2+T*T*(U+V)))
    def coeff(y):
        v=y[2:4];h=y[5];U,V,G,J=fpv.potentials(*y[:2])
        return v,h,T*T*G,np.diag(T*T*J),(T*fpv.k*np.exp(-y[4]))**2
    def bg(t,y):
        v,h,G,J,K=coeff(y)
        return np.r_[v,-3*h*v-G,h,-4*pi*v@v]
    sol=integrate(bg,(-1,-2.08),np.r_[x,H],.003)
    root=brentq(lambda t:sol.sol(t)[5],-2.08,-2)
    left,right=root-.01,root+.01
    def newton(t,y):
        v,h,G,J,K=coeff(sol.sol(t))
        d=y[:2];w=y[2:4];p=y[4]
        pd=4*pi*v@d-h*p
        return np.r_[w,-3*h*w-(J+K*np.eye(2))@d+4*v*pd-2*G*p,pd]
    def constraint(t,y):
        v,h,G,J,K=coeff(sol.sol(t))
        return K*y[4]+4*pi*(3*h*v@y[:2]+v@y[2:4]-(v@v)*y[4]+G@y[:2])
    v,h,G,J,K=coeff(sol.sol(left))
    Tmap=np.empty((4,4)); errors=[]; gauge_errors=[]; example=None
    def lift(t,y):
        b=sol.sol(t);v,h,G,J,K=coeff(b);v1=-3*h*v-G;h1=-4*pi*v@v
        p=y[4];p1=newton(t,y)[4]
        q=y[:2]+v*p/h
        dq=y[2:4]+(v1*p+v*p1)/h-v*p*h1/h**2
        return np.r_[q,dq]
    # Four independent, constraint-satisfying real solutions; small linear scaling arbitrary.
    for i in range(4):
        seed=np.eye(4)[i];p=(v@seed[2:]+(G+3*h*v)@seed[:2])/(v@v-K/(4*pi))
        y=integrate(newton,(left,right),np.r_[seed,p],.0005)
        Tmap[:,i]=y.y[:4,-1]
        if i==0:
            mid=y.sol(root)
            example=dict(input_metric=p,turn_fields=mid[:2].tolist(),turn_metric=mid[4],
                         output_metric=y.y[4,-1])
        errors.append(max(abs(constraint(t,y.sol(t))) for t in np.linspace(left,right,101)))
        # Independent flat-gauge GR integration well away from H=0.
        t0,t1=right-.005,right
        def flat(t,q):
            v,h,G,J,K=coeff(sol.sol(t))
            v1=-3*h*v-G;h1=-4*pi*v@v
            mass=J-8*pi*(3*np.outer(v,v)+(np.outer(v1,v)+np.outer(v,v1))/h-np.outer(v,v)*h1/h**2)
            return np.r_[q[2:],-3*h*q[2:]-(mass+K*np.eye(2))@q[:2]]
        f=integrate(flat,(t0,t1),lift(t0,y.sol(t0)),.0001)
        gauge_errors.append(np.linalg.norm(f.y[:,-1]-lift(t1,y.sol(t1)))/np.linalg.norm(f.y[:,-1]))
    v,h,G,J,K=coeff(sol.sol(right)); vv=np.outer(v,v)
    square=32*pi**2*vv*(v@v)/h**2
    gr=J+24*pi*vv+8*pi*(np.outer(v,G)+np.outer(G,v))/h-square
    fpv_limit=gr.copy();fpv_limit[0,1]+=square[0,1]/2;fpv_limit[1,0]+=square[1,0]/2
    vt=coeff(sol.sol(root))[0];n=vt/np.linalg.norm(vt)
    Dgr=-2*np.outer(n,n);Dfpv=Dgr.copy()
    Dfpv[1,0]*=.5;Dfpv[0,1]*=.5
    def direct(t):
        v,h,G,J,K=coeff(sol.sol(t))
        y=(h*fpv.gamma*fpv.lam/T)**2
        sine=np.sqrt(2*y/(1+np.sqrt(1-4*y)))
        cosine=np.sign(h)*np.sqrt(1-sine*sine)
        inv=-4*pi*fpv.gamma*fpv.lam*cosine/(3*sine*T)
        inv2=(4*pi*fpv.gamma*fpv.lam/(3*sine*T))**2
        vv=np.outer(v,v)
        return J+24*pi*vv-np.array([[18,9],[9,18]])*vv*(v@v)*inv2-6*inv*(np.outer(v,G)+np.outer(G,v))
    assert np.allclose(direct(right),fpv_limit,rtol=1e-10)
    overlaps=[]
    for dt in (-.01,-.001,-.0001,.0001,.001,.01):
        D=dt**2*direct(root+dt)
        overlaps.append(dict(offset_T=dt, difference_from_leading_norm=np.linalg.norm(D-Dfpv),
                             smooth_pole_residual=np.linalg.norm((2*np.eye(2)+D)@n)))
    return dict(unit_velocity=n.tolist(),GR_pole_residual=np.linalg.norm((2*np.eye(2)+Dgr)@n),
                FPV_pole_residual=np.linalg.norm((2*np.eye(2)+Dfpv)@n),overlaps=overlaps,
                finite_example=example,transfer_determinant=np.linalg.det(Tmap),tol=tol,t_turn=root*T,interval=[left*T,right*T],time_unit=T,max_constraint=max(errors),
                max_flat_GR_relative_error=max(gauge_errors),transfer=Tmap.tolist(),
                FPV_minus_GR_offdiag_T2=fpv_limit[0,1]-gr[0,1],GR_mass_T2=gr.tolist(),
                FPV_mass_classical_limit_T2=fpv_limit.tolist(),constraint_failure_control=constraint(left,np.array([0,0,0,0,1.])),
                background_density_ratio_at_comparison=3*h*h/(8*pi*T*T*fpv.rc))
if __name__=="__main__":
    runs=[calc(x) for x in (1e-10,1e-12)]
    assert max(r["max_constraint"] for r in runs)<1e-8
    assert max(r["max_flat_GR_relative_error"] for r in runs)<1e-7
    assert abs(runs[-1]["constraint_failure_control"])>.1
    assert np.max(abs(np.array(runs[0]["transfer"])-runs[1]["transfer"]))<1e-8
    print(json.dumps(runs,indent=2))
