"""Impose the helicity-one comoving momentum constraint at p+q on one slice."""
import json
import numpy as np
from quadratic import K,KH,T,adm,coeff,derivative,extrinsic,spacetime,pair

PT=np.eye(3)-np.outer(KH,KH)


def momentum(n,eps,shift):
    u,conn,extr=extrinsic(n,T,eps,shift)
    mixed=extr/u**2
    trace=np.trace(mixed,axis1=0,axis2=1)
    div=np.array([sum(derivative(mixed[j,i],j)+
                      sum(conn(j,j,h)*mixed[h,i]-conn(h,j,i)*mixed[j,h] for h in range(3))
                      for j in range(3))-derivative(trace,i) for i in range(3)])
    return PT@(np.fft.fftn(div,axes=(1,2,3))[(slice(None),*K)]/n**3/eps**2)


def test(n,eps,g):
    proj=lambda B:PT@coeff(B)@KH/eps**2
    m=momentum(n,eps,0)
    residual=momentum(n,eps,g)
    scalar=proj(adm(n,T,eps,0)); full=proj(adm(n,T,eps,g))
    direct=proj(spacetime(n,T,eps,g))
    shift=full-scalar
    err=float(np.max(abs(direct-full)))
    assert err<1e-7
    return dict(n=n,eps=eps,m=[pair(z) for z in m],residual_norm=float(np.linalg.norm(residual)),
                scalar=float(np.vdot(scalar,scalar).real),shift=float(np.vdot(shift,shift).real),
                interference=float(2*np.vdot(scalar,shift).real),total=float(np.vdot(full,full).real),
                v=[pair(z) for z in full],independent_projection_error=err),scalar,full


def run():
    # Fix the leading transverse coefficient using two amplitudes, then hold it fixed on all grids.
    m=(4*momentum(24,.0025,0)-momentum(24,.005,0))/3
    g=-2*(T*T)*m/(K@K)
    rows=[]; trials=[]
    for n,eps in [(12,.01),(16,.01),(16,.005),(24,.005),(24,.0025),(24,.00125)]:
        row,s,f=test(n,eps,g); rows.append(row); trials.append([s,f])
    assert rows[-2]["residual_norm"]/rows[-1]["residual_norm"]>3.8
    s,f=(4*np.array(trials[-1])-np.array(trials[-2]))/3
    v=f-s
    return dict(k=K.tolist(),transverse_momentum_without_shift=[pair(z) for z in m],
                G_positive_fourier_over_eps_squared=[pair(z) for z in g],rows=rows,
                leading=dict(scalar=float(np.vdot(s,s).real),shift=float(np.vdot(v,v).real),
                             interference=float(2*np.vdot(s,v).real),total=float(np.vdot(f,f).real)))
if __name__=="__main__":print(json.dumps(run(),indent=2))
