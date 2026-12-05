"""One-sided regular solutions on the released dilute turnaround history."""
from pathlib import Path
from math import pi, sqrt
import runpy,json
import numpy as np
from scipy.integrate import solve_ivp
p=runpy.run_path(str(Path(__file__).resolve().parents[1]/'fpv-prehistory/turnaround.py'))
V=p['potentials'];gl=p['gamma']*p['lam'];rc=p['rc'];T=1e18
def solve(fun,span,y,**kw):
    out=solve_ivp(fun,span,y,method='DOP853',rtol=1e-11,atol=1e-14,**kw)
    assert out.success
    return out

def root_state():
    psi=np.arccosh(sqrt((1-p['eps'])*(1+p['f'])/(2*p['f'])))/p['A']
    U,v,*_=V(0,psi)
    y=[0,psi,sqrt(2*(rc-U-v)),0,0,pi/2]
    def rhs(z,y):
        g=np.cosh(z);u=y[2:4];U,v,grad,_=V(*y[:2])
        if len(y)==6:
            s=np.sin(y[5]/g);c=-np.cos(y[5]/g)
        else:
            s=sqrt((u@u/(2*g*g)+U+v)/rc);c=-sqrt(1-s*s)
        h=g*s*c/gl
        out=[*u,*(u*(np.tanh(z)-3*h)-g*g*grad),h]
        if len(y)==6:out.append(np.tanh(z)*y[5]+4*pi*gl*(u@u))
        return out
    z=-np.arcsinh(T)
    y=solve(rhs,[0,-.05],y).y[:5,-1]
    y=solve(rhs,[-.05,z],y,max_step=.04).y[:,-1]
    g=np.cosh(z);u=y[2:4];U,v,*_=V(*y[:2])
    s=sqrt((u@u/(2*g*g)+U+v)/rc)
    def event(z,y):return y[5]
    event.terminal=True
    so=solve(rhs,[z,z-2],np.r_[y,g*np.arcsin(s)],events=event,max_step=.01)
    z=so.t_events[0][0];y=so.y_events[0][0]
    return np.sinh(z),np.r_[y[:2],T*y[2:4]/np.cosh(z),y[4],0.]

t0,y0=root_state();v=y0[2:4];n=v/np.linalg.norm(v);normal=np.array([-n[1],n[0]])
D=-2*np.outer(n,n);D[0,1]*=.5;D[1,0]*=.5
eig,E=np.linalg.eigh(D); negative=(1-np.sqrt(1-4*eig))/2;positive=1-negative
assert np.min(abs(normal@E))>.05
# A one-rolling-field control restores a regular transverse constant branch.
aligned=np.diag([-2.,0.])
assert np.array_equal(aligned@np.array([0.,1.]),[0.,0.])
# Nonresonance excludes logarithmic cancellation among the four leading powers.
roots=np.r_[negative,positive]
gaps=np.array([abs(a-b) for i,a in enumerate(roots) for b in roots[i+1:]])
assert min(abs(gaps-np.round(gaps)))>.01
def bg(x,y):
    v=y[2:4];U,W,G,_=V(*y[:2]);rho=v@v/(2*T*T)+U+W
    return np.r_[v,-3*y[5]*v-T*T*G,y[5],-4*pi*(v@v)*(1-2*rho/rc)]
def propagate(sign,eps,horizon):
    history=solve(bg,[0,sign*horizon],y0,dense_output=True)
    # Factor out |x|^r before integrating the regular fast branch.
    r=positive[0]
    def deriv(logabs,y):
        x=sign*np.exp(logabs);b=history.sol(x);v=b[2:4];h=b[5]
        _,_,G,J=V(*b[:2]);G*=T*T
        d=(gl*h/T)**2
        sn=np.sqrt(2*d/(1+np.sqrt(1-4*d)));cs=np.sign(h)*np.sqrt(1-sn*sn)
        ratio=x*4*pi*gl/(3*T*sn)
        A=x*x*(np.diag(T*T*J)+24*pi*np.outer(v,v)+np.eye(2)*(p['k']*T*np.exp(-b[4]))**2)
        A-=np.array([[18,9],[9,18]])*ratio**2*(v@v)*np.outer(v,v)
        A+=6*x*ratio*cs*(np.outer(v,G)+np.outer(G,v))
        u,w=y[:2],y[2:]
        return np.r_[w,-(2*r-1+3*h*x)*w-(r*(r-1)+3*h*x*r)*u-A@u]
    so=solve(deriv,np.log([eps,horizon]),np.r_[E[:,0],[0.,0.]])
    u,w=so.y[:2,-1],so.y[2:,-1]
    end=history.sol(sign*horizon);ve=end[2:4];ns=np.array([-ve[1],ve[0]])/np.linalg.norm(ve)
    return np.r_[horizon**r*u,sign*horizon**(r-1)*(r*u+w),horizon**r*(ns@u)]
out={}
for sign in [-1,1]:
    vals=[propagate(sign,e,.01) for e in [1e-4,1e-5,1e-6,1e-7]]
    err=[np.linalg.norm(a-b)/np.linalg.norm(b) for a,b in zip(vals,vals[1:])]
    assert err[-1]<1e-4 and err[-1]<err[0]/50
    out[str(sign)]=dict(endpoint=vals[-1].tolist(),successive_relative_changes=err)
print(json.dumps(dict(t0=t0,n=n.tolist(),positive=positive.tolist(),negative=negative.tolist(),entropy_overlap=abs(normal@E).tolist(),sides=out),indent=2))
