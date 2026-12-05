"""Finite-band matter curl of a free entropy field on the prescribed dust bounce."""
import importlib.util
import json
from pathlib import Path

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad_vec, solve_ivp

HERE = Path(__file__).resolve().parent
TIMES = np.array([-1000., -100., -10., -1., 0., 1., 10., 100., 1000.])
LO, HI = .0003, .03


def modes(k, initial, tol):
    """Integrate KG in y=asinh(t), scaling each mode by its initial amplitude."""
    eta = -3*(-initial)**(1/3)
    a = (-initial)**(2/3)
    z = 1-1j/(k*eta)
    pref = 3*k*np.exp(-1j*k*eta)/a
    g = pref*z
    gd = pref*((1j/(k*eta**2)-1j*k*z)/a-2*z/(3*initial))
    scale = np.abs(g)
    def rhs(y, state):
        h, hy = np.split(state, 2)
        return np.r_[hy, -np.tanh(y)*hy-k**2*np.cosh(y)**(2/3)*h]
    sol = solve_ivp(rhs, (np.arcsinh(initial),np.arcsinh(TIMES[-1])),
                    np.r_[g/scale,gd*np.hypot(1,initial)/scale], method="DOP853",
                    dense_output=True, rtol=tol, atol=tol*.01)
    if not sol.success:
        raise RuntimeError(sol.message)
    def evaluate(y):
        h, hy = np.split(sol.sol(y),2)
        s = scale if np.ndim(y)==0 else scale[:,None]
        return h*s, hy*s/np.cosh(y)
    return evaluate


def triangle(order, initial, tol):
    x, w = leggauss(order)
    low, high = np.log([LO,HI])
    lp = low+(x+1)*(high-low)/2
    lq = low+(x[None,:]+1)*(lp[:,None]-low)/2
    p, q = np.exp(lp), np.exp(lq)
    weights = w[:,None]*w[None,:]*(high-low)*(lp[:,None]-low)/4
    g, gd = modes(np.r_[p,q.ravel()],initial,tol)(np.arcsinh(TIMES))
    gp, gdp = g[:order,None,:], gd[:order,None,:]
    gq, gdq = (a[order:].reshape(order,order,-1) for a in (g,gd))
    det = gdp*gq-gp*gdq
    a = (1+TIMES**2)**(1/3)
    return (2/3)/((36*np.pi**2)**2*a**4)*np.sum(
        (weights*p[:,None]**2*q**2)[:,:,None]*abs(det)**2,axis=(0,1))


def checks():
    spec=importlib.util.spec_from_file_location("previous",HERE.parent/"vector-source/dust_bounce_transfer.py")
    previous=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    k=np.array([HI,.01,.003,LO])
    start=-1e7
    evaluate=modes(k,start,2e-12)
    g,gd=evaluate(np.arcsinh(TIMES))
    errors=[]
    for j,wave in enumerate(k):
        v,vy=previous.solve(wave,initial=start,tol=2e-12)
        errors.extend([abs(g[j,-1]/v-1),abs(gd[j,-1]/(vy/np.hypot(1,TIMES[-1]))-1)])
    pairs=[(0,3),(1,2),(0,1)]
    i,j=map(np.array,zip(*pairs))
    def flux(y):
        h,_=evaluate(y)
        return (k[j]**2-k[i]**2)*np.cosh(y)**(5/3)*h[i]*h[j]
    y0=np.arcsinh(start)
    h,ht=evaluate(y0)
    predicted=(1+start**2)*(ht[i]*h[j]-h[i]*ht[j])
    residuals=[]
    for l,t in enumerate(TIMES):
        y=np.arcsinh(t)
        change,_=quad_vec(flux,y0,y,epsabs=1e-29,epsrel=1e-10)
        predicted=predicted+change
        direct=(1+t*t)*(gd[i,l]*g[j,l]-g[i,l]*gd[j,l])
        residuals.append(float(max(abs(predicted-direct)/abs(direct))))
        y0=y
    equal=float(np.max(abs(gd*g-g*gd)))
    return dict(original_mode_max_relative=float(max(errors)),equal_leg_max=equal,
                kg_pairs=k[np.array(pairs)].tolist(),kg_max_relative_by_time=residuals)


def main():
    fine=triangle(32,-1e7,2e-12)
    runs={name:triangle(n,start,tol) for name,n,start,tol in [
        ("order_12",12,-1e7,2e-12),("order_20",20,-1e7,2e-12),
        ("looser_tolerance",32,-1e7,2e-10),("earlier_start",32,-1e8,2e-12)]}
    diagnostics=checks()
    diff={name:(v/fine-1).tolist() for name,v in runs.items()}
    assert np.all(fine>0) and max(abs(np.array(diff["order_20"])))<1e-6
    assert max(abs(np.array(diff["earlier_start"])))<1e-5
    assert max(abs(np.array(diff["looser_tolerance"])))<1e-5
    assert diagnostics["equal_leg_max"]<1e-15 and diagnostics["original_mode_max_relative"]<1e-6
    assert max(diagnostics["kg_max_relative_by_time"])<1e-5
    return dict(t_over_tB=TIMES.tolist(),band=[LO,HI],C_times_tB10=fine.tolist(),
        expanding_over_contracting_at_abs_t_1_10_100_1000=(fine[5:]/fine[3::-1]).tolist(),
        fractional_changes=diff,checks=diagnostics)


if __name__=="__main__":
    print(json.dumps(main(),indent=2,allow_nan=False))
