"""Independent homogeneous 3k tensor propagator for the boundary slope."""

import math

from scipy.optimize import brentq

from axial_dhost import COEFFICIENTS, density, integrate
from regular_axial import background


def independent_boundary_gain(early_phi, exit_phi, reference_phi, fixed_k, cells=2048):
    """Propagate a unit displacement with zero flux on a uniform clock grid.

    Varying only a3 at entry fixes A and Z throughout the cubic truncation.
    The difference therefore obeys d(V da/dt)/dt = -V F (3k/a_parallel)^2 a.
    Each step exponentiates that two-variable homogeneous generator with its
    coefficients evaluated at the clock midpoint. No forced-system RHS,
    endpoint projection helper, or adaptive perturbation solver is used.
    """
    def shear_residual(seed):
        h, y, s, _, _ = integrate(seed)(reference_phi)
        return 3 * s**2 / density(reference_phi, h, y) - 0.01

    seed = brentq(shear_residual, 0.0, 1e-5, xtol=5e-17)
    history, log_axis = background(seed, 5e-13)
    f2, f3 = COEFFICIENTS["x3"]
    step = (exit_phi - early_phi) / cells
    displacement, flux = 1.0, 0.0
    for index in range(cells):
        phi = early_phi + (index + 0.5) * step
        _, y, _, _, log_mean = history(phi)
        volume = math.exp(3 * log_mean)
        x = y**2 / 2
        frequency = 3 * abs(fixed_k) * math.exp(-log_axis(phi)) * math.sqrt(1 + f2*x**2 + f3*x**3)
        angle = frequency * step / y
        cosine = math.cos(angle)
        sine_over_frequency = math.sin(angle) / frequency if frequency else step / y
        displacement, flux = (
            cosine * displacement + sine_over_frequency * flux / volume,
            cosine * flux - sine_over_frequency * volume * frequency**2 * displacement,
        )

    # The normalized intrinsic-curvature projection contains 9 a3 + 2 A Z.
    return 9 * displacement
