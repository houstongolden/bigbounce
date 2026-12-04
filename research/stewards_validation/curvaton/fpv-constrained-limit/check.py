"""Local necessary matching residual on a specified expanding slice, Planck units."""
from pathlib import Path
import runpy,json
import numpy as np
from scipy.integrate import solve_ivp
model=runpy.run_path(str(Path(__file__).resolve().parents[1]/'fpv-independent/check.py'))
V=model['potentials']; rc=model['rhoC']; gl=model['g']*model['lam']
f=2.1e-15
psi=np.arccosh(np.sqrt((1-model['epsilon'])*(1+f)/(2*f)))/model['B']
y=np.array([0.,psi,np.sqrt(2*(rc-V(0,psi)[0])),0.,np.pi/2,0.])
# Cosmic time on logarithmically rescaled segments; avoid loss of Friedmann
# accuracy at late times by using the expanding density chart after t=0.02.
for left,right in zip([0,.02,.2,1,10,100,1e3,1e4,1e5,1e6],[.02,.2,1,10,100,1e3,1e4,1e5,1e6,3.63524e6]):
    span=right-left
    def flow(t,z):
        v=z[2:4]/span
        potential,grad,_=V(*z[:2]); r=(v@v/2+potential)/rc
        h=np.sin(2*z[4])/(2*gl) if left==0 else np.sqrt(r*(1-r))/gl
        return np.r_[span*v,span**2*(-3*h*v-grad),-4*np.pi*gl*span*(v@v) if left==0 else 0.,span*h]
    y[2:4]*=span
    sol=solve_ivp(flow,[0,1],y,method='DOP853',rtol=2e-12,atol=1e-15)
    assert sol.success
    y=sol.y[:,-1].copy();y[2:4]/=span
field=y[:2];v=y[2:4]; speed=np.linalg.norm(v);e=v/speed;n=np.array([-e[1],e[0]])
pot,grad,hess=V(*field);rho=pot+speed**2/2;sn=np.sqrt(rho/rc);cs=np.sqrt(1-sn**2)
H=sn*cs/gl; sq=(4*np.pi*gl/(3*sn))**2;scale=-4*np.pi*gl*cs/(3*sn)
result=dict(H=H,a=np.exp(y[5]),fields=field.tolist(),velocities=v.tolist(),normal=n.tolist(),rho_over_rc=rho/rc,tests=[])
for seed in ('field','velocity'):
    dq=n if seed=='field' else np.zeros(2)
    dn=np.zeros(2) if seed=='field' else H*n
    dv=dn-e*(grad@dq)/speed
    acceleration=-3*H*dv-hess*dq
    fd=[]
    for eps in [1e-5,5e-6]:
        acc=[]
        for h in [eps,-eps]:
            potential,g,_=V(*(field+h*dq))
            vp=e*np.sqrt(2*(rho-potential)-h*h*(dn@dn))+h*dn
            acc.append(-3*H*vp-g)
        fd.append(float(n@((acc[0]-acc[1])/(2*eps)-acceleration)/H**2))
    assert max(map(abs,fd))<1e-6
    for mixed in (9,18):
        coeff=np.array([[18,mixed],[mixed,18]])
        mass=np.diag(hess)+np.outer(v,v)*(24*np.pi-coeff*speed**2*sq)-6*scale*(np.outer(v,grad)+np.outer(grad,v))
        measured=[]
        for ratio in [0,1/16,1/32,1/64,1/128]:
            residual=n@(acceleration+3*H*dv+mass@dq)/H**2+ratio**2*(n@dq)
            measured.append(float(residual))
        closed=2*(18-mixed)*sq*speed**2*v[0]*v[1]*n[0]*n[1]/H**2 if seed=='field' else 0.
        assert abs(measured[0]-closed)<1e-6
        result['tests'].append(dict(seed=seed,mixed=-mixed,residual=measured,analytic_intercept=float(closed),fd_errors=fd))
print(json.dumps(result,indent=2))
