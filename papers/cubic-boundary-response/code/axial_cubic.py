"""Check the axial DHOST cubic action and regular scalar–tensor vertex."""


import math

from axial_dhost import BETA, GAMMA, matter


def local_terms(sol, axis, phi, coefficients):
    h,y,s,_,logmean = sol(phi)
    p,l = h-s,h+2*s
    x = y*y/2
    b = GAMMA*y**3
    g = matter(phi)[0]
    d = p-b/2
    sigma = x*(1-g+2*BETA*x)+4*BETA*x*x-p*p-2*p*l+6*h*b
    z = p+l-b
    c = sigma+2*z*d-d*d
    f2,f3 = coefficients
    f = 1+f2*x*x+f3*x**3
    grad = f-2*x*(2*f2*x+3*f3*x*x)
    return d,c,z,l-p,f,grad,math.exp(-2*axis(phi)),math.exp(3*logmean)
