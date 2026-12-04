"""Free-field limit of FPV Eqs. 25–30. Compare two coordinate descriptions."""
import math
import numpy as np
from scipy.integrate import solve_ivp


def transfer(angle, coefficient, dimensionless_k, tolerance):
    n = np.array([math.cos(angle), math.sin(angle)])
    # x = asinh(t/t_B); this removes friction on the free-field solution.
    # Multiplying the mass by t_B^2 cosh^2(x) yields a constant matrix.
    asymmetry = np.array([[0, 18-coefficient], [18-coefficient, 0]])/9
    mass = np.outer(n, n) * asymmetry
    def rhs(x, y):
        gradient = dimensionless_k**2 * math.cosh(x)**(4/3)
        return np.r_[y[2:], -gradient*y[:2] - mass @ y[:2]]
    sol = solve_ivp(rhs, (-1, 1), np.r_[n, [0, 0]], method="DOP853",
                    rtol=tolerance, atol=tolerance/100)
    assert sol.success
    return n @ sol.y[:2, -1]


def cosmic_transfer(angle, coefficient, dimensionless_k):
    """Independent time-coordinate integration with literal momentum substitution."""
    kappa, rho_critical, a_b = 2.0, 7.0, 1.3
    t_b = 1 / math.sqrt(3 * kappa * rho_critical)
    k = dimensionless_k * a_b / t_b
    gamma2_lambda2 = 3 / (kappa * rho_critical)
    n = np.array([math.cos(angle), math.sin(angle)])
    p = a_b**3 * math.sqrt(2 * rho_critical) * n
    counting = np.array([[18, coefficient], [coefficient, 18]])

    def rhs(t, y):
        u = t / t_b
        a = a_b * (1 + u*u)**(1/6)
        hubble = u / (3*t_b*(1 + u*u))
        sine_squared = 1 / (1 + u*u)
        inv_pi2 = kappa**2 * gamma2_lambda2 / (36 * a**4 * sine_squared)
        mass = np.outer(p,p) * (3*kappa/a**6 - counting*(p @ p)*inv_pi2/a**8)
        return np.r_[y[2:], -3*hubble*y[2:] - (k/a)**2*y[:2] - mass @ y[:2]]

    endpoint = t_b * math.sinh(1)
    sol = solve_ivp(rhs, (-endpoint, endpoint), np.r_[n, [0,0]], method="RK45",
                    rtol=1e-11, atol=1e-13)
    assert sol.success
    return n @ sol.y[:2, -1]


if __name__ == "__main__":
    # Zero k provides an analytic numerical control. The experiment uses k > 0.
    assert abs(transfer(math.pi/4, 9, 0, 1e-12) - math.cos(math.sqrt(2))) < 1e-12
    for k in [0.1, 1.0]:
        for coefficient in [9, 18]:
            values = [transfer(angle, coefficient, k, 1e-12) for angle in [0, math.pi/4]]
            for angle, v in zip([0, math.pi/4], values):
                assert abs(transfer(angle, coefficient, k, 1e-10) - v) < 1e-9
                assert abs(cosmic_transfer(angle, coefficient, k) - v) < 1e-10
            if coefficient == 18:
                assert abs(values[0]-values[1]) < 1e-10
            print(f"k t_B/a_B = {k:.1f}, coefficient = -{coefficient}: "
                  f"aligned = {values[0]:.9f}, rotated = {values[1]:.9f}")
