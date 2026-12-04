"""Deterministic equal-time spectator stress test. Requires only NumPy."""
from math import exp, log, pi, sqrt
import json
from pathlib import Path
import numpy as np
from numpy.polynomial.legendre import leggauss


def analytic(k, rms, length, scale):
    return pi**1.5 * rms**4 * k**2 * exp(-(k*length)**2/4) / (scale**4*length)


def direct(k, rms, length, scale, order, tail):
    """Integrate the Cartesian stress contraction in unshifted spherical p coordinates."""
    nodes, weights = leggauss(order)
    pmax = k + tail/length
    p = ((nodes+1)*pmax/2)[:,None]
    mu = nodes[None,:]
    qz = k-p*mu
    px = p*np.sqrt(1-mu**2)
    qx = -px
    q2 = qx**2+qz**2
    prefactor = (2*pi)**1.5 * rms**2 * length**3
    pp = prefactor*np.exp(-(p*length)**2/2)
    pq = prefactor*np.exp(-q2*length**2/2)
    # Pick p in the x-z plane. Transverse trace is invariant around z.
    kernel = .5*k*(px*qz + qx*p*mu)/scale**2
    integrand = 2*kernel**2 * pp*pq * p**2
    return float((pmax/2)/(4*pi**2) * weights@integrand@weights)


def scalar_baseline():
    """Integrate Zhu & Chen Eq. 7 using asymptotic positive-frequency data."""
    # x=-c_s k tau, u=sqrt(2 c_s k) v. Ignore O(1/x_start) vacuum correction.
    x, end = 200., .01
    u = np.exp(1j*x)
    du = 1j*u
    while x>end:
        h = -min(.015, .008*x, x-end)
        def force(t,y): return (2/t**2-1)*y
        k1,j1 = du, force(x,u)
        k2,j2 = du+h*j1/2, force(x+h/2,u+h*k1/2)
        k3,j3 = du+h*j2/2, force(x+h/2,u+h*k2/2)
        k4,j4 = du+h*j3, force(x+h,u+h*k3)
        u += h*(k1+2*k2+2*k3+k4)/6
        du += h*(j1+2*j2+2*j3+j4)/6
        x += h
    # z_s=sqrt(3)a/c_s and a(tau_end)=1. Exact finite-k / leading power=1+x².
    ratio=end**2 * abs(u)**2
    assert abs(ratio/(1+end**2)-1)<4e-5
    A,g,c,C=2.1e-9,1.e4,.002,.031
    return dict(linear_power_over_leading_limit=ratio,exact_finite_k_over_leading=1+end**2,
                x_initial=200.,x_final=end,adopted_As=A,adopted_g=g,adopted_C=C,
                published_scaling_at_cs_0002=C*A**2*g**2/c**4,
                published_vector_to_scalar_at_cs_1=(8/3)*C*A*g**2/log(g))


def main():
    rms,length,scale=.02,3.,.7
    records=[]
    for kl in (.05,.5,2.,sqrt(10),5.,8.):
        k=kl/length
        ref=analytic(k,rms,length,scale)
        coarse=direct(k,rms,length,scale,48,8)
        fine=direct(k,rms,length,scale,96,11)
        assert abs(fine/ref-1)<2e-10 and abs(coarse/ref-1)<3e-7
        records.append(dict(kL=kl,analytic=ref,quadrature=fine,relative_error=fine/ref-1,
                            coarse_relative_error=coarse/ref-1))
    k=1/length
    power=direct(k,rms,length,scale,64,9)
    for factor,measured in (
        (16,direct(k,2*rms,length,scale,64,9)/power),
        (1/16,direct(k,rms,length,2*scale,64,9)/power),
        (1/8,direct(k/2,rms,2*length,scale,64,9)/power),
    ):
        assert abs(measured/factor-1)<1e-10
    null=direct(0,rms,length,scale,64,9)
    assert null==0
    out=dict(rms=rms,correlation_length=length,scale_factor=scale,trace_power=records,
             zero_limit=null,total_source_variance=6*rms**4/(scale**4*length**6),
             scalar_only=scalar_baseline())
    Path(__file__).with_name('gaussian-results.json').write_text(json.dumps(out,indent=2)+'\n')
    print(max(abs(r['relative_error']) for r in records),out['scalar_only'])


if __name__=='__main__':
    main()
