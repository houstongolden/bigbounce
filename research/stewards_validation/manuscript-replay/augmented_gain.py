"""Measure the constrained six-component readout on both sides of D=0."""
import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from finite_gain import src,sol,axis,entry,exit_,unit,poly,reduced

def local(phi,wave,mu=None):
    st=sol(phi)
    n,k2=wave(phi)
    H,y,s=st[:3]
    D,C,_,F=src.principal(phi,st,n,poly)
    ell=H+(2-3*n[0]**2)*s
    delta=1.5*s*n[0]**2
    p=(3*H-ell)/2
    # Get the two velocities, lapse and xi by a direct joint solve.
    # Restore curvature analytically to avoid subtracting large position terms.
    raw=src.lagrangian_matrix(phi,st,n,0.,poly) if mu else None
    j=[3,4,6,7,8]

    # Probe subtraction leaks into structural zeros at large k.
    m=src.frame(H,s,n)[3]
    b=p+ell-.003*y**3
    diag=C+D*D+delta**2-2*D*b+m*m
    exact=np.array([[-1,0,b,1,0],[0,1,-delta,0,0],
        [b,-delta,diag,-D,m/2],[1,0,-D,0,0],[0,0,m/2,0,.25]])
    if mu:
        np.testing.assert_allclose(raw[np.ix_(j,j)],exact,rtol=1e-10,atol=2e-15)
    A=exact
    B=np.zeros((5,4))
    pressure,xpx,_,_,G=src.material(phi,y,poly)[:5]
    braid=.003*y**3
    base=pressure+delta**2-2*ell*p-p*p
    Q=np.array([[2*braid/3-2*ell-2*p,0],[2*delta,0],
                [2*pressure-2*xpx-base-3*H*braid-2*m*m,-m*m],
                [p-ell,delta],[-2*m,-m]])
    P=np.array([[2*base+2*braid*H+8*m*m,4*m*m],[4*m*m,2*m*m]])
    if mu:
        np.testing.assert_allclose(raw[j,:2],Q,rtol=1e-10,atol=2e-15)
        np.testing.assert_allclose(raw[:2,:2],P,rtol=1e-10,atol=2e-15)
    B[:,:2]=-Q
    B[3,:2]=[ell-p,-delta]
    B[2,0]-=G*k2
    B[:2,2:]=np.eye(2)*unit*math.exp(-3*st[4])
    vel=np.linalg.solve(A,B)
    if mu is None:
        force=-B[:,:2].T@vel
        force[:,:2]+=P+k2*np.diag([F,-F])
        return np.vstack((vel[:2],force/B[0,2]))/y
    np.testing.assert_allclose(vel[:2],y*reduced(phi,wave)[:2],rtol=1e-7,atol=1e-12)
    kap=math.sqrt(mu**2+k2)
    return np.vstack((kap*np.eye(4)[:2],vel[:3],vel[3]/kap))

def propagate(a,b,wave,tol):
    result=solve_ivp(lambda t,x:(local(t,wave)@x.reshape(4,4)).ravel(),
        (a,b),np.eye(4).ravel(),method='DOP853',rtol=tol,atol=tol*1e-5)
    assert result.success
    return result.y[:,-1].reshape(4,4)

def gain(A,B,M):
    _,R=np.linalg.qr(A)
    P=np.linalg.solve(R.T,(B@M).T).T
    _,vals,V=np.linalg.svd(P,full_matrices=False)
    x=np.linalg.solve(R,V[0])
    np.testing.assert_allclose([np.linalg.norm(A@x),np.linalg.norm(B@(M@x))],
                               [1,vals[0]],rtol=1e-6)
    return vals[0]

def run(deg,ratio):
    wave=src.directions(sol,axis,entry,ratio,math.radians(deg))
    cross=brentq(lambda f:src.principal(f,sol(f),wave(f)[0],poly)[0],
                 entry,exit_,xtol=1e-18)
    L=propagate(entry,cross,wave,1e-13)
    R=propagate(cross,exit_,wave,1e-13)
    direct=propagate(entry,exit_,wave,1e-13)
    for mu in (1e-6,1e-4,.01):
        A,B,C=[local(t,wave,mu) for t in (entry,cross,exit_)]
        # At the crossing the unit-u column is seen only by the shift.
        assert np.linalg.norm(B[:5,2])<1e-9*abs(B[5,2])
        assert np.linalg.matrix_rank(B)==4
        ab,bc,ac=gain(A,B,L),gain(B,C,R),gain(A,C,direct)
        diff=abs(gain(A,C,R@L)/ac-1)
        print(deg,ratio,mu,*('%.10g'%x for x in (ab,bc,ac,diff,np.linalg.cond(B))),flush=True)
        assert diff<1e-5 and ac<=ab*bc*(1+1e-5)
if __name__=='__main__':
    print('degrees ratio mu entry_cross cross_exit entry_exit split_relative cross_condition')
    for ratio in (1e-8,1e-4,.05,5,500,5000):
        for angle in (0,45,90):
            run(angle,ratio)
