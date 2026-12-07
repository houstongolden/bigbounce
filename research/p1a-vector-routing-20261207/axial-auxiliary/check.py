"""Verify temporal axial energies and the uniform curvature bound."""
import json
from math import asinh, hypot, pi

import numpy as np
from scipy.integrate import quad

PAULI = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])


def spectral_error():
    random = np.random.default_rng(2026120701)
    errors = []
    for _ in range(128):
        vector = random.normal(size=3)
        momentum = np.linalg.norm(vector)
        field = random.uniform(-3, 3)
        mass = random.uniform(0, 2)
        shift = field*np.eye(2) - np.einsum("i,ijk->jk", vector, PAULI)
        mixing = mass*np.eye(2)
        hamiltonian = np.block([[shift, mixing], [mixing, -shift]])
        positive = [hypot(momentum + field, mass), hypot(momentum - field, mass)]
        expected = np.sort(positive + [-energy for energy in positive])
        errors.append(float(np.max(np.abs(np.linalg.eigvalsh(hamiltonian) - expected))))
    return max(errors)


def loss(field, cutoff=1.0):
    """Massless log determinant increase from zero."""
    field = abs(field)
    if field <= cutoff:
        return field**4 / (12*pi**2)
    return (field*cutoff**3/3 - cutoff**4/4) / pi**2


def log_change(field, mass, cutoff=1.0):
    points = [abs(field)] if 0 < abs(field) < cutoff else None
    def integrand(momentum):
        increase = (hypot(momentum - field, mass) + hypot(momentum + field, mass)
                    - 2*hypot(momentum, mass))
        return momentum**2 * increase / (2*pi**2)
    return quad(integrand, 0, cutoff, points=points, epsabs=1e-15, epsrel=1e-13)[0]


def response(field, mass, cutoff=1.0):
    points = [field] if abs(field) < cutoff else None
    def integrand(momentum):
        return momentum**2 * mass**2 / hypot(momentum - field, mass)**3 / (2*pi**2)
    return quad(integrand, -cutoff, cutoff, points=points, epsabs=1e-12,
                epsrel=1e-10)[0]


def main():
    error = spectral_error()
    assert error < 1e-13
    fields = (-3., -1., -.6, -.15, 0., .1, .5, .9, 1., 1.1, 2., 3.)
    massless_error = max(abs(log_change(b, 0) - loss(b)) for b in fields)
    assert massless_error < 1e-13
    rows = []
    errors = []
    response_limit = 1 / pi**2
    for mass in (.001, .01, .05, .25, .5, 1., 3.):
        at_zero = mass**2 * (asinh(1/mass) - 1/hypot(1, mass)) / pi**2
        assert abs(response(0., mass) - at_zero) < 1e-13
        for field in fields:
            analytic = response(field, mass)
            assert 0 <= analytic < response_limit
            step = min(.0003, mass/20)
            def second_difference(delta):
                return (log_change(field + delta, mass) + log_change(field - delta, mass)
                        - 2*log_change(field, mass)) / delta**2
            numeric = (4*second_difference(step) - second_difference(2*step))/3
            errors.append(abs(analytic - numeric))
            rows.append(dict(mass=mass, field=field, curvature=analytic))
    assert max(errors) < 1e-6, max(errors)
    print(json.dumps(dict(cutoff=1, matrix_samples=128, max_spectrum_error=error,
        max_massless_integral_error=massless_error, massive_cases=len(rows),
        max_finite_difference_error=max(errors), loop_curvature_bound=response_limit,
        highest_sampled_loop_curvature=max(r["curvature"] for r in rows), checks=rows),
        indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
