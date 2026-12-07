"""Check the exact massless determinant on the original spatial Gaussian."""
import json
from math import exp, log, pi, sqrt

import numpy as np
from scipy.integrate import quad


def exact(field, cutoff=1.0):
    x = field/cutoff
    if x <= 1:
        return cutoff**4 / pi**2 * (-x*x/16 + 7*x**4/96)
    return cutoff**4 / (16*pi**2) * (2*log(x) + .5 - 1/(3*x*x))


def quadrature(field, cutoff=1.0):
    if field == 0:
        return 0.0
    def radial(momentum):
        squared = momentum*momentum
        def angle(cosine):
            determinant = (squared-field*field)**2 + (2*field*momentum*cosine)**2
            return sqrt(1-cosine*cosine) * log(determinant/(squared*squared))
        average = quad(angle, 0, 1, epsabs=2e-10)[0] * (4/pi)
        return momentum**3 * average / (8*pi**2)
    breaks = [field] if 0 < field < cutoff else None
    return quad(radial, 0, cutoff, points=breaks, epsabs=2e-10)[0]


def determinant_bounds():
    rng = np.random.default_rng(12072026)
    for _ in range(128):
        momentum = rng.normal(size=4)
        p2 = momentum@momentum
        mass, field = rng.uniform(.01, 4, size=2)
        s = p2 + mass**2
        determinant = (s-field**2)**2 + 4*field**2*(mass**2+momentum[2]**2)
        symmetric_square = (s+field**2)**2
        assert 0 < determinant <= symmetric_square
        shortfall = 4*field**2*(p2-momentum[2]**2)
        assert abs((symmetric_square-determinant)-shortfall) < 1e-11


def main():
    determinant_bounds()
    rows = []
    for field in (0., .005, .025, .08, .2, .5, .8, .98, 1., 1.02, 1.5, 2., 4., 8.):
        actual = quadrature(field)
        predicted = exact(field)
        assert abs(predicted - actual) < 1e-9, (field, predicted, actual)
        rows.append(dict(field=field, exact=predicted, quadrature=actual,
                         absolute_error=abs(predicted-actual)))
    bracket_bound = 1/exp(1) + 3/16
    massless_ceiling = 8*pi/(3*bracket_bound)
    print(json.dumps(dict(cutoff=1, determinant_samples=128,
        max_quadrature_error=max(row["absolute_error"] for row in rows),
        any_mass_species_ceiling=4*pi/3,
        massless_species_ceiling=massless_ceiling,
        dimensionless_massless_bound=bracket_bound/(16*pi**2), checks=rows),
        indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
