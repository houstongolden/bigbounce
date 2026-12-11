"""Homogeneous lapse contribution and axial-scale source of a DHOST tensor pair."""


from axial_dhost import BETA, GAMMA, COEFFICIENTS, matter


def coefficients(sol, phi):
    h,y,s,_,_ = sol(phi)
    x = y*y/2
    g,_,potential,_ = matter(phi)
    p,l,b = h-s,h+2*s,GAMMA*y**3
    f2,f3 = COEFFICIENTS["x3"]
    f = 1+f2*x*x+f3*x**3
    grad = 1-3*f2*x*x-5*f3*x**3
    c = (1-g)*x+6*BETA*x*x+3*h*b+.75*b*b
    return p,l,b,x,g,potential,f,grad,c
