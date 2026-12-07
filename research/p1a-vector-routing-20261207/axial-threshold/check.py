"""Evaluate the one-sided nonanalytic determinant contribution."""
import json
from math import pi, sqrt

from scipy.integrate import quad


def singular(mass, delta):
    if delta <= 0:
        return 0.0
    endpoint = sqrt(delta * (2*mass + delta))
    axial = mass + delta

    def gap(unit):
        longitudinal_energy = sqrt(mass**2 + (endpoint * unit)**2)
        return (2*mass + delta)*(1-unit**2)/(axial + longitudinal_energy)
    normalized = quad(lambda unit: gap(unit)**3, 0, 1, epsabs=1e-12)[0]
    return endpoint * delta**3 * normalized / (3*pi**2)


def leading(mass, delta):
    return 16 * sqrt(2*mass) * max(delta, 0)**3.5 / (105*pi**2)


def main():
    rows = []
    for mass in (0.25, 1.0, 4.0):
        assert singular(mass, -0.01*mass) == singular(mass, 0) == 0
        for fraction in (0.1, 0.03, 0.01, 0.003, 0.001, 0.0001, 0.000001):
            delta = mass*fraction
            exact = singular(mass, delta)
            ratio = exact / leading(mass, delta)
            assert abs(ratio - 1) < fraction / 2
            rows.append(dict(mass=mass, delta_over_mass=fraction,
                             singular=exact, leading=leading(mass, delta), ratio=ratio))
    print(json.dumps(dict(convention="minus log determinant per Dirac four-volume",
                          cases=rows), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
