"""Compare the three transfer gains with a proper-time metric replay."""
from proper_replay import start,end,replay
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from pathlib import Path
import numpy as np

def frame(t,mu):
    _,k,rates=flow(t,'augmented')
    kap=np.hypot(k,mu)
    return np.vstack((kap*np.eye(4)[:2],rates[:3],rates[3]/kap))

def transfer(a,b):
    result=solve_ivp(lambda t,f:(flow(t)@f.reshape(4,4)).ravel(),(a,b),np.eye(4).ravel(),
                     method='LSODA',rtol=3e-14,atol=3e-20)
    assert result.success
    return result.y[:,-1].reshape(4,4)

def gain(A,B,M):
    _,s,V=np.linalg.svd(A,full_matrices=False)
    return np.linalg.svd(B@M@(V.T/s),compute_uv=False)[0]

rows=np.loadtxt(Path(__file__).with_name('augmented-gain.txt'),skiprows=1)
assert len(rows)==54
errors=[]
for angle in (0,45,90):
    for ratio in (1e-8,1e-4,.05,5,500,5000):
        flow=replay(angle,ratio,2e-12,return_flow=True)
        cross=brentq(lambda t:flow(t,'augmented')[0],start,end,xtol=1e-17)
        L,R=transfer(start,cross),transfer(cross,end)
        for mu in (1e-6,1e-4,.01):
            row,=rows[(rows[:,0]==angle)&(rows[:,1]==ratio)&(rows[:,2]==mu)]
            A,B,C=[frame(t,mu) for t in (start,cross,end)]
            gains=np.array([gain(A,B,L),gain(B,C,R),gain(A,C,R@L)])
            err=max(abs(gains/row[3:6]-1))
            print(angle,ratio,mu,*('%.10g'%v for v in gains),err,flush=True)
            errors.append(err)
print('Maximum relative difference',max(errors))
assert max(errors)<1e-5
