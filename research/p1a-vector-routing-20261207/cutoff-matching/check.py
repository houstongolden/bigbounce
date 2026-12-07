"""Replay the massive axial and vector spatial-cutoff curvatures."""
import json
from math import asinh, exp, hypot, log, log1p, pi, sqrt

from scipy.integrate import quad


def spatial(mass, cutoff):
    energy = hypot(mass, cutoff)
    vector = cutoff**3 / (3 * pi**2 * energy)
    difference = -mass**2 / pi**2 * (asinh(cutoff / mass) - cutoff / energy)
    return vector, difference


def four_ball(mass, cutoff):
    x = cutoff / mass
    return -mass**2 / (2 * pi**2) * (log1p(x*x) - x*x / (1 + x*x))


def determinant_frequency_difference(mass, cutoff):
    def radial(momentum):
        energy = hypot(momentum, mass)
        frequency = quad(lambda w: (w*w + energy*energy)**-2,
                         0, float("inf"), epsabs=1e-10)[0] / pi
        return -8 * mass**2 * momentum**2 * frequency / (2 * pi**2)
    return quad(radial, 0, cutoff, epsabs=1e-11)[0]


def spatial_finite_shift(mass, cutoff, shift):
    """Angular and radial quadrature of determinant differences per shift squared."""
    def radial(momentum):
        unshifted = hypot(momentum, mass)
        def angular(cosine):
            projection = momentum * cosine
            split = hypot(projection, mass)
            common = unshifted**2 + shift**2
            axial_root = sqrt(common**2 - (2*shift*split)**2)
            vector_root = sqrt(common**2 - (2*shift*projection)**2)
            axial_pair = sqrt(2*(common + axial_root))
            vector_pair = sqrt(2*(common + vector_root))
            # Rationalization keeps both differences accurate at tiny shift.
            vector_change = (
                4*shift**2 - 2*(2*shift*projection)**2 / (common + vector_root)
            ) / (vector_pair + 2*unshifted)
            pair_difference = -8*shift**2*mass**2 / (
                (axial_root + vector_root)*(axial_pair + vector_pair)
            )
            return vector_change/shift**2, pair_difference/shift**2
        return tuple(
            momentum**2 * quad(lambda cosine: angular(cosine)[i], -1, 1,
                               epsabs=1e-12)[0] / (4*pi**2)
            for i in (0, 1)
        )
    return tuple(quad(lambda k: radial(k)[i], 0, cutoff, epsabs=1e-12)[0]
                 for i in (0, 1))


def main():
    checks = []
    for mass in (0.01, 0.05, 0.1, 0.3, 1.0, 2.0, 5.0):
        vector, difference = spatial(mass, 1.0)
        numeric = determinant_frequency_difference(mass, 1.0)
        assert abs(numeric - difference) < 2e-11
        step = min(0.001, mass/50)
        left, right = (spatial_finite_shift(mass, 1.0, shift)
                       for shift in (step, 2*step))
        finite_check = [(16*a-4*b)/6 for a,b in zip(left,right)]
        errors = [abs(a-b) for a,b in zip(finite_check,(vector,difference))]
        assert max(errors) < 3e-9, (mass, errors)
        checks.append(dict(mass=mass, vector=vector, axial_minus_vector=difference,
                           frequency_quadrature=numeric,
                           finite_shift_vector=finite_check[0],
                           finite_shift_difference=finite_check[1],
                           max_finite_shift_error=max(errors)))
    large_cutoff = 10_000.0
    offset = spatial(1.,large_cutoff)[1] - four_ball(1.,large_cutoff)
    expected_offset = -(log(2)-0.5) / pi**2
    matched_cutoff = 2 / sqrt(exp(1)) * large_cutoff
    matched_offset = spatial(1.,large_cutoff)[1] - four_ball(1.,matched_cutoff)
    assert abs(offset - expected_offset) < 3e-10
    assert abs(matched_offset) < 3e-10
    print(json.dumps(dict(cutoff=1, checks=checks, asymptotic_control=dict(
        spatial_cutoff=large_cutoff, equal_cutoffs_offset=offset,
        predicted_equal_cutoffs_offset=expected_offset,
        matched_four_ball_cutoff=matched_cutoff, matched_offset=matched_offset)),
        indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
