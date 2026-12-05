"""Evaluate two Wick contractions with the first uniform-field kernel in Eq. 90."""
from functools import lru_cache
import json
from pathlib import Path

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad
from scipy.special import sici

SCALAR_POWER = 2.1e-9


def time_integral(x, y, r, g):
    # u = tau / tau_end, c_s = 1, z_end = -2r. J[n] integrates exp(i*w*u)/u**n.
    z = -2*r
    w = -z*(x+y)
    initial, final = np.exp(1j*w*g), np.exp(1j*w)
    j0 = final*np.expm1(1j*w*(g-1))/(1j*w)
    si_g, ci_g = sici(w*g)
    si_1, ci_1 = sici(w)
    moments = [j0, ci_g-ci_1 + 1j*(si_g-si_1)]
    for n in range(2, 5):
        moments.append((final-initial/g**(n-1)+1j*w*moments[-1])/(n-1))
    j0,j1,j2,j3,j4 = moments
    inverse = (1/x**2+1/y**2)/(2*z*z)
    return abs(z)*((j2+1j*z*(x+y)*j1-z*z*x*y*j0)/4
                   -inverse*(9*j4+3j*z*(x+y)*j3-z*z*x*y*j2))


def time_check(x, y, r, g):
    z = -2*r
    w = -z*(x+y)
    def amplitude(u):
        v = z*u
        shape = ((1+1j*v*(x+y)-v*v*x*y)/4
                 -(x*x+y*y)*(3+1j*x*v)*(3+1j*y*v)/(2*x*x*y*y*v*v))
        return abs(z)*shape/u**2
    def integrate(part, weight):
        return quad(lambda u:part(amplitude(u)), 1, g, weight=weight, wvar=w,
                    epsabs=2e-10, epsrel=3e-12, limit=300)[0]
    value = (integrate(np.real,'cos')-integrate(np.imag,'sin')
             +1j*(integrate(np.imag,'cos')+integrate(np.real,'sin')))
    return float(abs(value-time_integral(x,y,r,g))/abs(value))


@lru_cache(maxsize=8)
def quadrature(order):
    return leggauss(order)


def spectra(r, g, order):
    # y is the smaller radial leg. Both orientations are included in the weights.
    nodes,weights = quadrature(order)
    upper = 1/r
    lower = max(1/(r*g), 1-upper)
    if lower >= upper:
        return np.zeros(2)
    cuts = sorted({lower, upper, *(v for v in (0.5,upper-1) if lower<v<upper)})
    result = np.zeros(2)
    for left,right in zip(cuts,cuts[1:]):
        log_span=np.log(right/left)
        y=left*np.exp((nodes[:,None]+1)*log_span/2)
        wy=y*weights[:,None]*log_span/2
        lo=np.maximum(y,1-y)
        hi=np.minimum(upper,1+y)
        width=hi-lo
        x=lo+width*(1+nodes)/2
        wx=width*weights/2
        parallel=(y*y-(x-1)*(x+1))/2
        perp2=(y-parallel)*(y+parallel)
        factor=wx*wy*perp2/(x*y)**2 * abs(time_integral(x,y,r,g))**2
        # Eq. 81 uses each orientation's squared direct projection.
        result[0]+=np.sum(factor*(parallel**2+(1-parallel)**2))
        # e.q = -e.p. Each orientation of the symmetric kernel has (a - 1/2).
        result[1]+=np.sum(factor*2*(parallel-0.5)**2)
    return result*SCALAR_POWER**2


def mode_pair_check():
    rng=np.random.default_rng(20261204)
    n=200_000
    def normal():
        return (rng.normal(size=n)+1j*rng.normal(size=n))/np.sqrt(2)
    p_mode,q_mode=normal(),normal()
    k=np.array([0,0,4])
    e=np.array([1,0,0])
    rows=[]
    for p in [np.array([1,0,2]),np.array([2,0,1])]:
        q=k-p
        first=int((k@p)*(e@p))
        second=int((k@q)*(e@q))
        amplitude=first*(p_mode*q_mode)+second*(q_mode*p_mode)
        power=float(np.mean(abs(amplitude)**2))
        exact=(first+second)**2
        assert abs(power-exact)<0.015*max(exact,1)
        rows.append(dict(p=p.tolist(),q=q.tolist(),exact=exact,sampled=power,
                         doubled_direct=2*(first**2+second**2),samples=n))
    return rows


if __name__ == '__main__':
    checks=[time_check(*args) for args in [(1.1,.6,.3,32),(.9999,.00015,1,10000),
                                            (8.4,8.1,.1,128),(.9,.5,.3,1024)]]
    assert max(checks)<1e-8
    rows=[]
    for g in (32,128,1024,10000):
        for r in (.1,.3,1.):
            orders=(96,192,384)
            values=[spectra(r,g,n) for n in orders]
            direct,both=values[-1]
            ratios=[v[1]/v[0] for v in values]
            change=max(abs(values[-2]/values[-1]-1))
            rows.append(dict(g=g,k_over_kmax=r,direct=direct,both_contractions=both,
                             ratio=ratios[-1],orders=orders,relative_refinement=change,
                             by_order=[v.tolist() for v in values]))
            assert 0<both<=direct and change<0.005
    report=dict(scalar_power=SCALAR_POWER,sound_speed=1,time_relative_errors=checks,
                finite_mode_pairs=mode_pair_check(),spectra=rows)
    Path(__file__).with_name('results.json').write_text(json.dumps(report,indent=2)+'\n')
    for row in rows:
        print('{g:5} {k_over_kmax:3.1f} {direct:.6g} {both_contractions:.6g} {ratio:.5f} {relative_refinement:.2g}'.format(**row))
