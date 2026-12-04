"""Finite-k classical MS transfer against FPV effective mass on a shared GR background."""
from pathlib import Path
import csv,json,runpy
import numpy as np
from scipy.integrate import solve_ivp

here=Path(__file__).resolve().parent
m=runpy.run_path(str(here.parent/'fpv-independent/check.py'))
initial=json.loads((here.parent/'fpv-constrained-limit/result.json').read_text())
T=3635240.; V=m['potentials']; gl=m['g']*m['lam']; rc=m['rhoC']
start=np.r_[initial['fields'],T*np.array(initial['velocities']),np.log(initial['a'])]
grid=np.linspace(1,2,41)

def trial(tol,d):
    def unpack(y):
        v=y[2:4]/T;pot,g,hess=V(*y[:2]);rho=pot+v@v/2
        return v,g,hess,rho,np.sqrt(8*np.pi*rho/3),np.exp(y[4])
    def flow(x,y):
        v,g,_,_,H,_=unpack(y)
        return np.r_[T*v,T*T*(-3*H*v-g),T*H]
    def solve(fun,span,y,**kwargs):
        out=solve_ivp(fun,span,y,method='DOP853',rtol=tol,atol=tol*.003,**kwargs)
        assert out.success
        return out
    before=solve(flow,[1,1-3*d],start,dense_output=True).sol
    after=solve(flow,[1,2+3*d],start,dense_output=True).sol
    def background(x):return unpack((before if x<1 else after)(x))
    def F(x):
        v,_,_,_,H,a=background(x)
        return a**3*np.outer(v,v)/H
    def matrices(x):
        v,g,hess,rho,H,a=background(x)
        derivative=(F(x-2*d)-8*F(x-d)+8*F(x+d)-F(x+2*d))/(12*d*T)
        ref=np.diag(hess)-8*np.pi*derivative/a**3
        sn=np.sqrt(rho/rc);cs=np.sqrt(1-rho/rc)
        sq=(4*np.pi*gl/(3*sn))**2;scale=-4*np.pi*gl*cs/(3*sn)
        base=np.diag(hess)-6*scale*(np.outer(v,g)+np.outer(g,v))
        def eff(c):return base+np.outer(v,v)*(24*np.pi-(v@v)*sq*np.array([[18,c],[c,18]]))
        return np.array([ref,eff(9),eff(18)])
    v,g,_,_,H0,a0=background(1)
    e=v/np.linalg.norm(v);n=np.array([-e[1],e[0]])
    q=np.column_stack((n,0*n));p=T*np.column_stack((-e*(g@n)/np.linalg.norm(v),H0*n))
    z=np.tile(np.stack((q,p)),(3,1,1,1))
    tracks=[]
    for K in [1/16,1/4,1.]:
        def rhs(x,y):
            _,_,_,_,H,a=background(x); q,p=y.reshape(3,2,2,2).transpose(1,0,2,3)
            mass=matrices(x)+(K*H0*a0/a)**2*np.eye(2)
            return np.stack((p,-3*T*H*p-T*T*(mass@q)),axis=1).ravel()
        out=solve(rhs,[1,2],z.ravel(),t_eval=grid).y.T.reshape(len(grid),3,2,2,2)
        out[:,:,1]/=T*H0
        tracks.append(out)
    masses=np.array([matrices(x) for x in grid])/H0**2
    return np.array(tracks),np.max(abs(masses[:,1:]-masses[:,:1]),axis=(0,2,3)),[background(x)[3]/rc for x in [1,2]]

coarse,_,_=trial(2e-10,2e-4)
fine,dm,rho=trial(2e-12,1e-4)
change=float(np.max(abs(fine-coarse)))
assert change<1e-7
with (here/'trajectories.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['k_over_aH_initial','t_over_t_initial','mass','seed','Qphi','Qpsi','dQphi_over_Hinitial','dQpsi_over_Hinitial'])
    for ik,K in enumerate([1/16,1/4,1.]):
        for it,x in enumerate(grid):
            for j,method in enumerate(['GR','printed','minus18']):
                for l,seed in enumerate(['displacement','velocity']):
                    w.writerow([K,x,method,seed,*fine[ik,it,j,:,:,l].ravel()])
delta=abs(fine[:,:,1:]-fine[:,:,:1])
out=dict(simultaneous_refinement_max=change,density_fraction=rho,mass_residuals=dm.tolist(),intervals={})
for endpoint in [1.25,2.]:
    out['intervals'][str(endpoint)]=np.max(delta[:,grid<=endpoint],axis=(1,3,4)).tolist()
print(json.dumps(out,indent=2))
