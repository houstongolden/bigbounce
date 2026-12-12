"""Endpoint amplification for four even modes in explicitly specified norms."""
import sys,math,hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
root=Path(sys.argv[1]).resolve()
if not __debug__:
    raise RuntimeError("Enable assertions")
for name,digest in {
    "axial_dhost":"1ccd885e6f12fb6a1bd2c2868a3142ed2a01668903d6ee144443fdef6ba967bd",
    "oblique_dhost":"d2979f4e94225ee754268420fced61824ce8a6ec8d81ca6feb5d29fb93e0482a",
    "regular_axial":"3ad101400fe12e91538c76a1d430c73260d44b2395bf85d0dab4dc70da8f7b82"
}.items():
    assert hashlib.sha256((root/(name+".py")).read_bytes()).hexdigest()==digest
sys.path.insert(0,str(root))
import oblique_dhost as src
from regular_axial import background

entry = brentq(lambda p:src.matter(p)[0]-1,-.12,0.)
exit_ = brentq(lambda p:src.matter(p)[0]-1,0.,.16)
sol,axis = background(1.7725099365127051e-6,5e-13)
unit = math.exp(3*sol(entry)[4])*abs(sol(entry)[0])
poly = src.COEFFICIENTS['x3']
even = [0,1,3,4]
J = src.J6[np.ix_(even,even)]
mus = (1e-6,1e-5,1e-4)


def reduced(phi,wave):
    # Reconstruct the even block from the zero-gradient action and the
    # exact canonical inverse, adding spatial curvature analytically.
    state = sol(phi)
    n,k2 = wave(phi)
    H,y,s = state[:3]
    basis,tensor,ell,m = src.frame(H,s,n)
    p = (3*H-ell)/2
    delta = 1.5*s*n[0]**2
    b = .003*y**3
    D,C,_,F = src.principal(phi,state,n,poly)
    G = src.material(phi,y,poly)[4]
    raw = src.lagrangian_matrix(phi,state,n,0.,poly)
    Q = raw[[3,4,6,7,8],:2].copy()
    Q[3] = [p-ell,delta]
    Q[2,0] += G*k2
    pot = raw[:2,:2]+k2*np.diag([F,-F])
    unit_local = unit/math.exp(3*state[4])
    Z = np.eye(4)[:2]
    mom = np.eye(4)[2:]*unit_local
    source = -Q@Z
    source[:2] += mom
    t = np.array([D,delta,1.,D-(p+ell-b),-2*m])
    lapse = t@source/C
    u,v,_,xi,sigma = source
    aux = np.array([xi,v,0*u,u+xi,4*sigma])+np.outer(t,lapse)
    return np.vstack((aux[:2],(pot@Z+Q.T@aux)/unit_local))/y


def frames(phi,wave,structured=False):
    state = sol(phi)
    n,k2 = wave(phi)
    k = math.sqrt(k2)
    H,y,s = state[:3]
    D,C,speeds,F = src.principal(phi,state,n,poly)
    G = src.material(phi,y,poly)[4]
    delta = 1.5*s*n[0]**2
    P = np.array([[C*(sum(speeds)-F),(F-G)*delta],[(F-G)*delta,F]])
    chol = np.linalg.cholesky(P).T
    Z,T,U,W = np.eye(4)
    U,W = np.array([U,W])*unit/math.exp(3*state[4])
    generator = reduced(phi,wave) if structured else src.system(phi,sol,wave,poly,unit)[0][np.ix_(even,even)]
    assert abs(D)>1e-7
    metric = np.vstack((k*Z,k*T,y*generator[:2]))
    frames = [metric]
    for mu in mus:
        X = (D*k*Z+mu**2*G*U/k)/(D**2+mu**2*G**2)
        h = k*T-delta*X
        a = (D*U+delta*W-G*k2*Z)/C
        frames.append(np.vstack((chol@np.array([X,h]),math.sqrt(C)*a,W)))
    return frames


def transfer(deg,ratio,method='DOP853',rtol=1e-10,reverse=False,structured=False):
    wave = src.directions(sol,axis,entry,ratio,math.radians(deg))
    def flow(phi,flat):
        if structured:
            return (reduced(phi,wave)@flat.reshape(4,4)).ravel()
        g,_ = src.system(phi,sol,wave,poly,unit)
        assert np.max(abs(g[np.ix_(even,[2,5])])) < 1e-9
        return (g[np.ix_(even,even)]@flat.reshape(4,4)).ravel()
    interval = (exit_,entry) if reverse else (entry,exit_)
    answer = solve_ivp(flow,interval,np.eye(4).ravel(),rtol=rtol,atol=rtol*1e-4,method=method)
    assert answer.success
    M = answer.y[:,-1].reshape(4,4)
    defect = np.linalg.norm(M.T@J@M-J,np.inf)
    gains = []
    for start,finish in zip(*(frames(phi,wave,structured) for phi in interval),strict=True):
        R = np.linalg.solve(start.T,(finish@M).T).T
        u,s,vh = np.linalg.svd(R)
        # Recover and propagate the maximizing initial state.
        initial = np.linalg.solve(start,vh[0])
        assert abs(np.linalg.norm(start@initial)-1)<1e-7
        assert abs(np.linalg.norm(finish@M@initial)/s[0]-1)<1e-7
        gains.append(s[0])
    return np.array(gains),defect,M


if __name__=='__main__':
    print("deg ratio metric mu1e-6 mu1e-5 mu1e-4 symplectic_defect",flush=True)
    for ratio in (.05,.5,5.,50.,500.):
        for deg in (0,45,90):
            gains,defect,_ = transfer(deg,ratio)
            print(deg,ratio,*("%.9g"%g for g in gains),"%.4g"%defect,flush=True)
