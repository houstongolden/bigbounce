"""Finite-k Einstein/decaying-fluid benchmark in conformal Newtonian gauge."""
import json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

HERE=Path(__file__).resolve().parent
phase=json.loads((HERE.parent/"phase-resolved-decay/results.json").read_text())
units=json.loads((HERE.parent/"phase-resolved-decay/horizon.json").read_text())
D=phase["rate"]; C=phase["sigma_energy_over_3M2m2"]; R=phase["fixed_radiation"]
A=units["aosc_over_aB"]*units["m_tB"] # (aH)tB/aB at N=0
EPOCHS=[1.,.1,.02]


def quantities(y):
    h=np.exp(.5*np.logaddexp(*y))
    c,r=np.exp(y)/h**2
    return h,c,r,D/h


def background(offset,tol):
    def eq(n,y):
        h,c,r,d=quantities(y)
        return [-3-d,-4+d*c/r]
    s=solve_ivp(eq,(0,13),[np.log(C)+offset,np.log(R)],rtol=tol,atol=tol*.01,
                method="DOP853",dense_output=True,max_step=.08)
    assert s.success
    epochs=[brentq(lambda n:quantities(s.sol(n))[0]/D-goal,0,13,xtol=1e-13) for goal in EPOCHS]
    return s.sol,np.array(epochs)


def integrate(k,tol,step):
    bg,epochs=background(0,tol*.1)
    if k/A>.1: raise ValueError("initial gradient exceeds benchmark k/(aH) cut")
    def params(n):
        h,c,r,d=quantities(bg(n))
        return c,r,d,(k/(A*np.exp(n)*h))**2
    def rhs(n,y):
        dc,dr,uc,ur,phi=y
        c,r,d,K=params(n)
        ell=1-(3*c+4*r)/2
        phin=-phi+1.5*(c*uc+4*r*ur/3)
        return [-K*uc+3*phin-d*phi,-4*K*ur/3+4*phin+d*c/r*(dc-dr+phi),
                (ell-1)*uc+phi,ell*ur+dr/4+phi+d*c/r*(.75*uc-ur),phin]
    vel=-C/(3*C+4*R)
    s=solve_ivp(rhs,(0,epochs[-1]),[1,0,vel,vel,0],rtol=tol,atol=tol*1e-6,
                method="DOP853",dense_output=True,max_step=step)
    assert s.success
    def diagnostics(n):
        dc,dr,uc,ur,phi=s.sol(n); c,r,d,K=params(n)
        z=-phi+(c*dc+r*dr)/(3*c+4*r)
        terms=np.array([K*phi,4.5*(c*uc+4*r*ur/3),1.5*(c*dc+r*dr)])
        return z,np.sqrt(K),abs(sum(terms))/(1+sum(abs(terms)))
    diag=[diagnostics(t) for t in np.unique(np.r_[s.t,np.linspace(0,epochs[-1],501)])]
    return dict(k=k,initial_k_over_aH=k/A,epochs=epochs.tolist(),
                zeta=[float(diagnostics(t)[0]) for t in epochs],
                k_over_aH=[float(diagnostics(t)[1]) for t in epochs],
                max_constraint_residual=float(max(d[2] for d in diag)),accepted_steps=len(s.t)-1)


def main():
    offsets=[-.0002,-.0001,.0001,.0002]
    a,b,c,d=[background(x,2e-12)[1] for x in offsets]
    separate=(a-8*b+8*c-d)/.0012
    rows=[]
    for k in [0.,1e-9,3e-7,3e-6,3e-5,.0003,.001,.003]:
        coarse=integrate(k,1e-8,.16); fine=integrate(k,5e-10,.08)
        fine["max_zeta_step_change"]=float(max(abs(np.subtract(fine["zeta"],coarse["zeta"]))))
        assert fine["max_zeta_step_change"]<1e-6
        assert fine["max_constraint_residual"]<2e-6
        rows.append(fine)
    np.testing.assert_allclose(rows[0]["zeta"],separate,atol=2e-8,rtol=0)
    return dict(initial_dust=C,fixed_radiation=R,epoch_H_over_Gamma=EPOCHS,
                separate_universe_derivatives=separate.tolist(),rows=rows)


if __name__=="__main__": print(json.dumps(main(),indent=2))
