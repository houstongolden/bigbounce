"""Ilyas et al. Case 1 plus a Bianchi I axial principal-action screen."""


import math

import numpy as np
from scipy.integrate import solve_ivp


BETA, GAMMA = 5., .003


COEFFICIENTS = {"bare": (0., 0.), "x2": (5000., 0.), "x3": (0., 2e6), "mixed": (300., 6e5)}


PHI_RANGE = (-.16, .16)


def profile(phi, c, left, right):
    expansion, contraction = math.exp(left*phi), math.exp(right*phi)
    return c/(expansion+contraction), -c*(left*expansion+right*contraction)/(expansion+contraction)**2


def matter(phi, g_sign=1):
    g, gp = profile(phi, g_sign*2.2, -math.sqrt(200), math.sqrt(200)/2)
    v, vp = profile(phi, -2e-8, -math.sqrt(20), 100*math.sqrt(20))
    return g, gp, v, vp


def rhs(phi, h, y, s, g_sign=1):
    g, gp, v, vp = matter(phi,g_sign)
    ray = (1-g)*y*y/2 + BETA*y**4/4 - v + 3*h*h + 3*s*s
    k = 1-g + 6*GAMMA*h*y + 3*BETA*y*y
    field = (3*(1-g)*h + 9*GAMMA*h*h*y - gp*y/2 + 3*BETA*h*y*y)*y + vp
    dy = (1.5*GAMMA*y*y*ray-field)/(k+1.5*GAMMA**2*y**4)
    dh = (GAMMA*y*y*dy-ray)/2
    return dh, dy, -3*h*s


def integrate(s0, rtol=2e-11):
    g, _, v, _ = matter(0)
    b = (1-g)/2
    a = 3*BETA/4
    discriminant = b*b-4*a*(v+3*s0*s0)
    if discriminant <= 0:
        raise ValueError("bounce constraint has no real field velocity")
    y0 = math.sqrt((-b+math.sqrt(discriminant))/(2*a))
    initial = (0., y0, s0, 0., 0.)

    def flow(phi, state):
        h, y, s, _, _ = state
        if y <= 0:
            raise ValueError("field clock must be monotone")
        return np.array((*rhs(phi,h,y,s), 1., h))/y

    parts = [solve_ivp(flow, (0., end), initial, rtol=rtol,
                       atol=(1e-14,1e-13,1e-15,1e-13,1e-13), dense_output=True,
                       method="DOP853") for end in PHI_RANGE]
    if not all(part.success for part in parts):
        raise RuntimeError("background integration failed")
    return lambda phi: parts[int(phi>=0)].sol(phi)


def density(phi,h,y):
    g, _, v, _ = matter(phi)
    return (1-g)*y*y/2+3*BETA*y**4/4+3*GAMMA*h*y**3+v
