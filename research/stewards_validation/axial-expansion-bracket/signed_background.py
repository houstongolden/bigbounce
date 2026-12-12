"""Independent constraint-differentiated evolution for the axial benchmark with either shear orientation."""
from math import exp, sqrt
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

beta, gamma = 5., .003

def profile(field, amplitude, a, b):
    u, v = exp(a*field), exp(b*field)
    return amplitude/(u+v), -amplitude*(a*u+b*v)/(u+v)**2

def matter(field):
    g, dg = profile(field, 2.2, -sqrt(200), sqrt(200)/2)
    potential, dp = profile(field, -2e-8, -sqrt(20), 100*sqrt(20))
    return g, dg, potential, dp

def flow(field, state, initial_shear):
    h, y, logvol, _ = state
    shear = initial_shear*exp(-logvol)
    g, dg, _, dp = matter(field)
    x = y*y/2
    braid = gamma*y**3
    rho_y = y*(1-g+6*beta*x+9*h*gamma*y)
    # Time derivative of the Friedmann constraint, paired with Raychaudhuri.
    system = [[6*h-3*braid, -rho_y], [2, -gamma*y*y]]
    source = [(dp-dg*x)*y-18*h*shear**2, -2*x*(1-g+2*beta*x)-3*h*braid-6*shear**2]
    dh, dy = np.linalg.solve(system, source)
    return np.array([dh, dy, 3*h, h+2*shear])/y

entry = brentq(lambda p: matter(p)[0]-1, -.1, 0, xtol=1e-16)
exit_field = brentq(lambda p: matter(p)[0]-1, 0, .15, xtol=1e-16)

def branch(shear, end, method):
    g, _, v, _ = matter(0)
    y = brentq(lambda y: (1-g)*y*y/2 + 3*beta*y**4/4 + v + 3*shear**2, .1, .15)
    run = solve_ivp(flow, (0, end), [0,y,0,0], args=(shear,), method=method,
                    rtol=2e-12, atol=1e-16, dense_output=True)
    assert run.success
    return run.sol
