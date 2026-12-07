"""Compute and verify the local real-temporal axial instability interval."""
import json
from math import asinh, hypot, pi, sqrt

from scipy.integrate import quad
from scipy.optimize import brentq


def shape(mass):
    return mass*mass*(asinh(1/mass)-1/hypot(1, mass))


def peak_derivative_numerator(x):
    return (x/hypot(1,x))**3 - 2*(asinh(x)-x/hypot(1,x))


def curvature(mass, copies=9):
    return 1/(3*pi) - copies*shape(mass)/pi**2


def quadrature_curvature(mass, copies=9):
    integral = quad(lambda p: p*p*mass*mass / hypot(p,mass)**3, 0, 1,
                    epsabs=1e-13)[0]
    return 1/(3*pi) - copies*integral/pi**2


def main():
    peak_mass = 1/brentq(peak_derivative_numerator, 1/sqrt(2), 8, xtol=1e-14)
    lower = brentq(curvature, .01, peak_mass, xtol=1e-14)
    upper = brentq(curvature, peak_mass, 8, xtol=1e-14)
    samples = [.01, .25, lower, .5, peak_mass, 1.0, upper, 4.0]
    errors = [abs(curvature(m)-quadrature_curvature(m)) for m in samples]
    assert max(errors) < 1e-12
    assert lower < .5 < 1 < upper
    assert curvature(.5) < 0
    assert curvature(.5, copies=3) > 0
    print(json.dumps(dict(
        scope="Nine copies, maximal Einstein–Cartan coupling, cutoff equal to unreduced Planck mass",
        negative_curvature_mass_ratio_open_interval=[lower, upper],
        maximum_shape_mass_ratio=peak_mass, maximum_shape=shape(peak_mass),
        curvature_over_cutoff_squared_at_half_mass=curvature(.5),
        analytic_mass_uniform_shape_bound=1/(3*sqrt(3)),
        max_quadrature_error=max(errors)), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
