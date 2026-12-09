"""Check analytic e-fold pumps by finite-differencing their conformal primitives."""
import math

import numpy as np

from coupled_modes import END, FLUID, LAM, R0, RF, W, coefficients, shear_integral

angles = np.array([0, .25, .5, 1/math.sqrt(2), .95, 1])
step = 1e-4


def primitives(n):
    r = R0 * math.exp(LAM*n)
    u = math.sqrt(r/(1+r))
    a = math.exp(END-n)
    h = math.exp(FLUID*(n-END)) * math.sqrt(1+r)
    d = a*h
    beta_delta = 2/LAM * (math.asinh(math.sqrt(RF)) - math.asinh(math.sqrt(r)))
    dz = angles * math.exp(2*beta_delta)
    dx = np.sqrt(1-angles**2) * math.exp(-beta_delta)
    m = dz*dz/(dx*dx + dz*dz)
    phi_eta = d * math.sqrt(3*(1+W)/(1+r))
    sk = d*u*(3*m-1)
    plus = d*u / math.sqrt(2) * 3 * (1-m)
    denominator = -2*d-sk
    return d, a, plus, np.stack((
        2*a*a*phi_eta**2/denominator,
        a*a*sk,
        2*a*a*plus**2/denominator,
        2*a*a*phi_eta*plus/denominator,
    ))


max_error = 0
for n in np.linspace(0, END, 128):
    d, a, plus, _ = primitives(n)
    derivative = (primitives(n+step)[3]-primitives(n-step)[3])/(2*step*a*a*d)
    r = R0 * math.exp(LAM*n)
    h_rate = FLUID + LAM/2*r/(1+r)
    base = 2-h_rate
    mass = LAM/2*(2*h_rate-LAM/2*r/(1+r))
    expected = np.stack((
        base - mass + derivative[0],
        base + derivative[1] + derivative[2],
        base + derivative[1] + 2*(plus/d)**2,
    ), axis=1)
    _, _, _, _, pump, mixing = coefficients(n, .05, angles, False)
    errors = (np.max(abs(expected-pump)), np.max(abs(derivative[3]-mixing)))
    max_error = max(max_error, *errors)
assert max_error < 3e-8
print(f"Finite-difference check, 768 coefficient evaluations: maximum absolute error {max_error:.3e}")

# At fixed instantaneous angle, the dimensionless off-diagonal pump starts
# at order r. The nominal order sqrt(r) contributions cancel analytically.
m = .5
q_parallel = 3*m - 1
expected = -math.sqrt(3*(1+W)) * (3/math.sqrt(2)) * (1-m) * (6*m-LAM*q_parallel/4)
for r in (1e-10, 1e-12, 1e-14):
    n = math.log(r/R0)/LAM
    delta = shear_integral(RF) - shear_integral(r)
    m_final = m/(m+(1-m)*math.exp(6*delta))
    *_, mixing = coefficients(n, .05, np.array([math.sqrt(m_final)]), False)
    measured = mixing[0]/r
    assert abs(measured-expected) < 1e-4
    print(f"r={r:g}, even off-diagonal pump / r: {measured:.8f} (limit {expected:.8f})")
