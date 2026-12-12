"""Check the principal limit with raw ADM matrices at selected field values."""
from pathlib import Path
import sys
import math
import mpmath as mp
mp.mp.dps = 65
import numpy as np
from scipy.optimize import brentq
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
import oblique_dhost as src
from regular_axial import background

if not __debug__:
    raise RuntimeError("Enable assertions")
sol,axis = background(1.7725099365127051e-6,5e-13)
left = brentq(lambda p:src.matter(p)[0]-1,-.1,0.)
right = brentq(lambda p:src.matter(p)[0]-1,0.,.15)
poly = src.COEFFICIENTS['x3']


roundoff = []


def test(phi,wave,k,extended):
    st = sol(phi)
    H,y,s = st[:3]
    n = wave(phi)[0]
    z = n[0]**2
    D,C,speeds,F = src.principal(phi,st,n,poly)
    _,_,_,_,G,fx,fxx = src.material(phi,y,poly)
    dH,dy,ds = src.rhs(phi,H,y,s)
    ell = H+(2-3*z)*s
    delta = 1.5*s*z
    dd = 1.5*ds*z+9*s*s*z*(1-z)
    Dd = dH-ds+dd-.0045*y*y*dy
    Gd = -(fx+y*y*fxx)*y*dy
    # Central field derivative is only used for a lower-order term.
    def coef(p):
        return src.principal(p,sol(p),wave(p)[0],poly)[1]
    Cd = y*(coef(phi+1e-8)-coef(phi-1e-8))/2e-8
    mu2 = 1e-10
    if extended:
        # Use the frozen zero-gradient matrix, then add the exact curvature
        # terms in high precision. Background and reference speeds stay binary64.
        raw = mp.matrix(src.lagrangian_matrix(phi,st,n,0.,poly).tolist())
        k,F,G,D,C,ell,delta,dd,Dd,Gd,Cd,H,mu2 = map(mp.mpf,
            (k,F,G,D,C,ell,delta,dd,Dd,Gd,Cd,H,mu2))
        roundoff.append(float(abs(raw[7,7])))
        if extended == 2:
            # The longitudinal shift has no square in the exact kinetic form.
            raw[7,7] = 0
        D,delta = -raw[7,6],raw[7,1]
    L = D*D+mu2*G*G
    # Map columns of I to (zeta,chi,u,w) with u,w per volume.
    X,h,a,w = [mp.eye(4)[i,:] for i in range(4)] if extended else np.eye(4)
    R = (C*a-delta*w)/k
    Z = (D*X-mu2*G*R/L)/k
    U = k*(G*X+D*R/L)
    T = (h+delta*X)/k
    if extended:
        raw[0,0] += F*k*k
        raw[1,1] -= F*k*k
        raw[2,2] -= F*k*k
        raw[0,6] += G*k*k
        raw[6,0] += G*k*k
        pos,mom = mp.zeros(3,4),mp.zeros(7,4)
        pos[0,:],pos[1,:] = Z,T
        mom[0,:],mom[1,:] = U,w
        aux = raw[3:,3:]**-1*(mom-raw[3:,:3]*pos)
        Zd,Td = aux[0,:],aux[1,:]
        rate = raw[:3,:3]*pos+raw[:3,3:]*aux-3*H*mom[:3,:]
        Ud,wd = rate[0,:],rate[1,:]
    else:
        positions = np.array([Z,T,0*X])
        mom = np.array([U,w,0*X])
        M = src.lagrangian_matrix(phi,st,n,k*k,poly)
        aux = np.linalg.solve(M[3:,3:],np.vstack((mom,np.zeros((4,4))))-M[3:,:3]@positions)
        Zd,Td = aux[:2]
        Ud,wd = (M[:3]@np.vstack((positions,aux))-3*H*mom)[:2]
    Xd = ((Dd-ell*D)*k*Z+D*k*Zd+mu2*(Gd+ell*G)*U/k+mu2*G*Ud/k-2*(D*Dd+mu2*G*Gd)*X)/L
    hd = k*(Td-ell*T)-dd*X-delta*Xd
    ad = (Dd*U+D*Ud+dd*w+delta*wd-(Gd-2*ell*G)*k*k*Z-G*k*k*Zd-Cd*a)/C
    if extended:
        full = np.array([list(row/k) for row in (Xd,hd,ad,wd)],dtype=float)
        k,F,G,delta,C = 1.,float(F),float(G),float(delta),float(C)
    else:
        full = np.array([Xd,hd,ad,wd])
    scale = np.diag([math.sqrt(C),1,math.sqrt(C),1])
    # Independently compute target upper-left entry from trace of the old spectrum.
    mix = (F-G)*delta/math.sqrt(C)
    target = np.array([[0,0,1,0],[0,0,0,1],[F-sum(speeds),-mix,0,0],[ -mix,-F,0,0]])
    return np.linalg.norm(scale@full@np.linalg.inv(scale)/k-target,np.inf)


def G_at(phi):
    return src.material(phi,sol(phi)[1],poly)[4]


for extended in (0,1,2):
    print(("binary64 direct","65-digit solve, rounded zero-gradient matrix","65-digit solve, exact longitudinal shift zero")[extended])
    errors = []
    for deg in (0,23,45,71,90):
        wave = src.directions(sol,axis,left,1,math.radians(deg))
        crossing = brentq(lambda p: src.principal(p,sol(p),wave(p)[0],poly)[0],0,right)
        for phi in (left,brentq(G_at,left,0),0.,crossing,brentq(G_at,0,right),right):
            errors.append([test(phi,wave,k,extended) for k in (1.,10.,100.,1000.,10000.)])
    print(len(errors),"locations per k, maximum infinity norm of normalized generator mismatch")
    peak = np.max(errors,axis=0)
    for k,value in zip((1.,10.,100.,1000.,10000.),peak,strict=True):
        print("k",k,"error %.6g"%value)
    if extended==2:
        assert np.all(np.isfinite(peak)) and peak[-1]<.01
        assert np.all(peak[2:]*np.array([100,1000,10000])<50)
print("Max spurious shift square %.4g"%max(roundoff))
assert max(roundoff)<1e-14
