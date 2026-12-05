"""Finite-k dust-bounce state, resolved homogeneous mass turn-on, and matched decay."""
from pathlib import Path
import json
import sys
import numpy as np
from scipy.integrate import solve_ivp
from match import A,early,late,phase

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"vector-source"))
from dust_bounce_transfer import solve
from mass_onset import ALPHA,BETA,MU,U,transfer

H0=2*U/(3*(1+U**2))
A0=(1+U**2)**(1/3)
pack=lambda x:np.stack([np.real(x),np.imag(x)],axis=-1).tolist()


def onset(q,X):
    def rhs(t,y):
        mass=MU**2*(10*t**3-15*t**4+6*t**5) if t<1 else MU**2
        return y[1],-3*y[1]/(1+2*t)-(mass+(q/(A0*H0))**2/(1+2*t))*y[0]
    run=solve_ivp(rhs,(0,1.001),X,method="DOP853",dense_output=True,rtol=2e-13,atol=1e-16)
    assert run.success
    position,vel=run.sol(1)
    dt=3e-5
    derivative=sum(c*run.sol(1+i*dt)[0] for i,c in [(-2,1),(-1,-8),(1,8),(2,-1)])/(12*dt)
    assert abs(derivative-vel)<2e-10
    return np.array([position,vel/MU])


def initial(q):
    if q==0: return 1j*np.array([ALPHA,BETA])
    g,gy=solve(q)
    return np.array([g,gy/(np.hypot(1,U)*H0)])/np.pi


def wr(x):
    return float(np.imag(x[0]*x[1].conjugate()-x[0].conjugate()*x[1]))


def response(q,direction,tol=2e-10):
    # Normalize each real quadrature to protect the tiny out-of-phase one.
    scale=np.max(abs(direction))
    sol,err=early(q,tol,direction/scale)
    row=late(q,sol,200,tol)
    return scale*np.array(row["zeta"]),float(err)


def main():
    rows=[]
    for q in (0.,1e-6,.0003,.03):
        X=initial(q); out=onset(q,X)
        row=dict(q=q,dust_exit=pack(X),H_equal_m=pack(out),k_over_am=q/A)
        if q:
            expected=18*q**3/(np.pi**2*A0**3*H0)
            finalwr=expected*3**(-1.5)/MU
            cov=np.real(np.outer(out,out.conjugate()))
            row.update(exit_W_ratio=wr(X)/expected,onset_W_ratio=wr(out)/finalwr,
                       covariance_dimensionless=cov.tolist(),covariance_det_from_mode=wr(out)**2/4)
            # Tiny quadrature makes the determinant of the rounded covariance ill-conditioned.
            assert abs(wr(out)/finalwr-1)<1e-6
        if q in (0.,1e-6):np.testing.assert_allclose(out,1j*np.array(phase["entropy_direction"]),atol=1e-7)
        if q==.0003:
            basis=np.array([response(q,b)[0] for b in np.eye(2)])
            z=out@basis
            direct=response(q,out.real)[0]+1j*response(q,out.imag)[0]
            np.testing.assert_allclose(direct,z,atol=1e-5,rtol=2e-8)
            ref=np.array(json.loads(Path(__file__).with_name("results.json").read_text())["rows"][-1]["matches"][-1]["zeta"])
            row.update(decay_jacobian=basis.tolist(),zeta_complex=pack(z),zeta_rms=abs(z).tolist(),
                       rms_ratio_to_previous=(abs(z)/abs(ref)).tolist(),
                       direct_complex_max_difference=float(max(abs(direct-z))),
                       covariance_propagation=np.einsum("ij,ik,jk->k",cov,basis,basis).tolist())
            np.testing.assert_allclose(abs(z)**2,row["covariance_propagation"],rtol=1e-12)
        rows.append(row)
    return dict(phase_reference="positive-frequency upstream convention; limiting plateau is +i",rows=rows)
if __name__=="__main__":print(json.dumps(main(),indent=2))
