"""Dimensionless single-mode curvature transfer for the prescribed smooth histories."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import quad, solve_ivp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "smooth-history"))
import solve as bg

Y = np.arcsinh(1.)
NODES, WEIGHTS = np.polynomial.legendre.leggauss(8)
NODES, WEIGHTS = (NODES+1)/2, WEIGHTS/2


def calculate(row):
    width = row["width_y"]
    c = 1+bg.W
    def enthalpy(y):
        return c+(bg.WE-bg.W)*bg.step((y-bg.YS+width)/(2*width))*(1-bg.step((y+width)/(2*width)))
    def dloga(y, _):
        return 2*np.tanh(y)/(3*enthalpy(y))
    def solve(eq, bounds, state, dense=False):
        result = solve_ivp(eq,bounds,state,method="DOP853",rtol=2e-12,atol=2e-14,dense_output=dense)
        assert result.success
        return result
    segments=[]
    for sign in [-1,1]:
        state=[0.]
        for lo,hi in [(0.,sign*width),(sign*width,sign*Y)]:
            s=solve(dloga,(lo,hi),state,True)
            segments.append((min(lo,hi),max(lo,hi),s.sol))
            state=s.y[:,-1]
    def loga(y):
        for lo,hi,sol in segments:
            if lo-1e-14<=y<=hi+1e-14:
                return sol(y)[0]
        raise ValueError(y)
    def generator(y,k,regular=True):
        h=enthalpy(y)
        t=np.tanh(y)
        ch=np.cosh(y)
        la=loga(y)
        b=c*ch*np.exp(-3*la)/h**2
        u=k*k*c
        if not regular:
            return np.array([[0.,b*t*t],[-u*np.exp(la)*ch*(1-2/ch**2)/t**2,0.]])
        if abs(y)<width*.01:
            # log(a cosh y)/y² = integral_0^1 [1+p(vy)] tanh(vy)/y dv.
            ratio=sum(w*v*(1+2/(3*enthalpy(v*y))) *
                      (np.tanh(v*y)/(v*y) if y else 1.) for v,w in zip(NODES,WEIGHTS))
            log_ac=ratio*y*y
        else:
            log_ac=la+np.log1p(2*np.sinh(y/2)**2)
        ac=np.exp(log_ac)
        diff=np.expm1(log_ac)/np.sinh(y)**2 if y else (1+2/(3*h))/2
        return np.array([[-u*b*t,b*t*t],[-u*(ac-diff)-u*u*b,u*b*t]])
    def march(k, points, mat, regular=True):
        for lo,hi in zip(points,points[1:]):
            mat=solve(lambda y,v:(generator(y,k,regular)@v.reshape(2,2)).ravel(),
                      (lo,hi),mat.ravel()).y[:,-1].reshape(2,2)
        return mat
    def transform(y,k):
        # (R,Pi_tilde) -> (R,Pi)
        return np.array([[1.,0.],[-k*k*c/np.tanh(y),1.]])
    def transfer(k):
        return transform(Y,k)@march(k,[-Y,-width,0.,width,Y],np.linalg.inv(transform(-Y,k)))
    k=np.sqrt(3)*bg.P/np.sqrt(8*np.pi*row["rho_c_unreduced_planck4"])
    mat=transfer(k)
    assert abs(np.linalg.det(mat)-1)<1e-9
    zero=transfer(0)
    integral=quad(lambda y:generator(y,0)[0,1],-Y,Y,points=[-width,0,width],epsabs=1e-12)[0]
    np.testing.assert_allclose(zero,[[1,integral],[0,1]],atol=2e-11,rtol=0)
    result=dict(width_y=width,kappa=k,matrix_R_Pi=mat.tolist(),determinant=float(np.linalg.det(mat)),
        zero_mode_integral=integral,k_over_a_absH_at_entry_exit=[k*np.cosh(y)/(np.exp(loga(y))*bg.P*abs(np.tanh(y))) for y in [-Y,Y]])
    if width==.2:
        # Independent singular flux ODE on each open side, plus leading Taylor bridge.
        # Traceless generator at y=0 is nilpotent, so this bridge has unit determinant.
        errors=[]
        for eps in [.04,.02,.01,.005,.0025]:
            left=march(k,[-Y,-width,-eps],np.eye(2),False)
            bridge=np.eye(2)+2*eps*generator(0.,k)
            right=transform(eps,k)@bridge@np.linalg.solve(transform(-eps,k),left)
            test=march(k,[eps,width,Y],right,False)
            errors.append(dict(epsilon=eps,max_entry_error=float(np.max(abs(test-mat)))))
        assert all(a['max_entry_error']>b['max_entry_error'] for a,b in zip(errors,errors[1:]))
        assert errors[-1]['max_entry_error']<1e-6
        result['singular_flux_bridge']=errors
    return result


if __name__=='__main__':
    rows=json.loads((HERE.parent/'smooth-history/results.json').read_text())['cases']
    print(json.dumps([calculate(r) for r in rows],indent=2))
