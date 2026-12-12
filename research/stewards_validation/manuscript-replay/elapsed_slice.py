"""Recover the elapsed-clock row by backwards propagation from D=0."""
from math import exp
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from proper_replay import left, right, start, end, seed, profiles, background

def data(t,mixed):
    state = (left if t<0 else right)(t)
    phi,y,H,N,S = state
    s = seed*exp(-3*N)
    X = y*y/2
    a,b = (300,600000) if mixed else (0,2000000)
    F = 1+a*X**2+b*X**3
    G = 1-3*a*X**2-5*b*X**3
    D = H-s-.0015*y**3
    C = X*(1-profiles(phi)[0]+30*X+.018*H*y+.000054*X**2)
    return D,C,F,G,H,s,exp(N+2*S),exp(3*N)

star = brentq(lambda t:data(t,False)[0],0,end,xtol=1e-17)
Xdot = right(star)[1]*background(star,right(star))[1]
for mixed in (False,True):
    _,_,_,G,H,s,A,V = data(star,mixed)
    Q = -9*s*s/G
    def rhs(t,x):
        D,C,F,G,H,s,a,v = data(t,mixed)
        q = Q*(A/a)**2
        z,P = x[:2],x[2:4]
        u = P/v
        alpha = (D*u-(3*s*(D+3*s)+G*q)*z)/C
        dz = 3*s*z+D*alpha
        xi = u+dz-(2*D+3*s)*alpha
        return np.r_[dz,v*(F*q*z+G*q*alpha-3*s*xi),-alpha]
    results = []
    for method in ("DOP853","Radau"):
        # Two independent current states. T starts at zero at the crossing.
        flow = solve_ivp(rhs,(star,start),[1,0,0,V,0,0],method=method,
                         rtol=2e-11,atol=1e-18,dense_output=True)
        assert flow.success
        # Subtract the entry offset to impose synchronization at entry.
        row = -flow.y[4:,-1]
        assert 7.459 < row[1] < 7.461
        p = H-s
        readout = np.vstack(([1.,0.]+p*row, Xdot*row))
        determinant = np.linalg.det(readout)
        np.testing.assert_allclose(determinant,Xdot*row[1],rtol=1e-13)
        assert .14 < determinant < .36
        np.testing.assert_allclose(np.linalg.solve(readout,readout@[.4,-.7]),
                                   [.4,-.7],atol=1e-12,rtol=0)
        assert np.all(flow.sol(star)[4:]==0)
        print("mixed" if mixed else "cubic",method,"R U",*row,
              "det",determinant,"Ricci det",4*Q*determinant,
              "U if reset at bounce",-flow.sol(0)[5])
        results.append(row)
    np.testing.assert_allclose(*results,rtol=2e-8,atol=1e-15)
