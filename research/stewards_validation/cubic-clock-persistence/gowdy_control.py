"""Proper-phase projection of arXiv:2010.12549 Eqs. (1)-(2), lambda=1."""
from scipy.special import j0,j1
import numpy as np
import sympy as sp

if not __debug__:
    raise RuntimeError("Assertions required")


def check_series():
    # Laurent modes in exp(i u), using the inverse phase through second order.
    z,J,K,t = sp.symbols('z J K t')
    sin = (z-1/z)/(2*sp.I)
    cos = (z+1/z)/2
    a = -J
    b = (J**2/2-t*J*K)/4
    dx1 = -a*sin
    dx2 = (a*a/2-b)*2*sin*cos
    assert sp.expand(dx2+a*cos*dx1+b*2*sin*cos)==0
    second = -sin*dx2-cos*dx1**2/2
    third = 2*sp.expand(second).coeff(z,3)
    assert sp.expand(third-5*J**2/16-t*J*K/8)==0


check_series()


def project(t,b,n):
    # z = x + pi/2, transverse log difference p. Constant parts cancel.
    x = np.arange(n)*2*np.pi/n
    c,s = np.cos(x),np.sin(x)
    J,K = j0(t),j1(t)
    f = b*b*(t*t*(J*J+K*K)-2*t*J*K*c*c)-2*b*J*c
    fx = 4*b*b*t*J*K*c*s+2*b*J*s
    px = -2*b*J*s
    pt = -1/t-2*b*K*c
    np.testing.assert_allclose(fx,t*pt*px,rtol=1e-12,atol=1e-16)
    # Time constraint f_t = t(p_t^2+p_x^2)/2 - 1/(2t).
    ft = b*b*(2*t*J*J-2*t*(J*J-K*K)*c*c)+2*b*K*c
    np.testing.assert_allclose(ft,t*(pt*pt+px*px)/2-1/(2*t),atol=1e-14)
    length = np.exp(f/2)
    r = length/length.mean()
    freq = np.fft.fftfreq(n,1/n)
    spec = np.fft.fft(r)
    spec[0] = 0
    freq[0] = 1
    correction = np.fft.ifft(spec/(1j*freq)).real
    u = x+correction-correction[0]
    # Direct intrinsic curvature difference using the axial metric connection.
    contrast = (2*b*J*c+fx*px/2)/(2*r*r)
    ricci = 2*np.mean(contrast*np.cos(3*u)*r)
    warp = 9*2*np.mean(b*J*c*np.cos(3*u)*r)
    np.testing.assert_allclose(ricci,warp,atol=2e-15)
    return ricci/b**3


for t in (.5,1.,2.,3.,5.):
    J,K = j0(t),j1(t)
    formula = 9*J*(5*J**2/16+t*J*K/8)
    estimates = []
    for n in (256,1024):
        vals = [project(t,b,n) for b in (.04,.02,.01)]
        a,b = [(4*y-x)/3 for x,y in zip(vals,vals[1:])]
        estimate = (16*b-a)/15
        np.testing.assert_allclose(estimate,formula,atol=2e-9,rtol=0)
        estimates.append(estimate)
    print('t %g predicted %.11g grids %.11g %.11g'%(t,formula,*estimates))
