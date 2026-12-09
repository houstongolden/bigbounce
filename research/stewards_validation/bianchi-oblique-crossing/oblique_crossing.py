"""Directional Hubble crossing for the constant-w Bianchi I screening case."""
import json
import math
import random

W = -0.0029
LAMBDA = 3 * (1 - W)
FINAL_SHEAR = 0.01
BAND = 2000
INITIAL_SHEAR = 1e-22
SHAPES = {
    "slow_axisymmetric": (-2, 1, 1),
    "fast_axisymmetric": (-1, -1, 2),
    "maximal_span": (-math.sqrt(3), 0, math.sqrt(3)),
}


def endpoint(initial_shear):
    folds = math.log(FINAL_SHEAR / initial_shear) / LAMBDA
    mean_log = (1 + 3 * W) * folds / 2
    mean_log += (math.log1p(FINAL_SHEAR) - math.log1p(initial_shear)) / 2
    shear_integral = 2 / LAMBDA * (
        math.asinh(math.sqrt(FINAL_SHEAR)) - math.asinh(math.sqrt(initial_shear))
    )
    return mean_log, shear_integral


def solid_angle(desired, scales, n_phi):
    """Analytically integrate in |cos(theta)|, then midpoint in azimuth."""
    x, y, z = scales
    fraction = 0.0
    for i in range(n_phi):
        phi = 2 * math.pi * (i + 0.5) / n_phi
        plane = x * math.cos(phi)**2 + y * math.sin(phi)**2
        if desired >= max(plane, z):
            fraction += 1
        elif desired > min(plane, z):
            crossing = math.sqrt((desired - plane) / (z - plane))
            fraction += crossing if z > plane else 1 - crossing
    return fraction / n_phi


def limiting_initial_shear(axis):
    lower, upper = math.log(1e-40), math.log(FINAL_SHEAR)
    for _ in range(100):
        midpoint = (lower + upper) / 2
        background, integral = endpoint(math.exp(midpoint))
        if background + axis * integral >= math.log(BAND):
            lower = midpoint
        else:
            upper = midpoint
    return math.exp((lower + upper) / 2)


def verify_directions():
    mean_log, integral = endpoint(INITIAL_SHEAR)
    desired = math.exp(2 * (mean_log - math.log(BAND)))
    draws = 200_000
    rng = random.Random(113421)
    rows = {}
    for label, orientation in SHAPES.items():
        scales = [math.exp(-2 * integral * q) for q in orientation]
        # Use the principal axis opposite the degenerate plane as z for the
        # two axisymmetric fixtures.
        if label == "slow_axisymmetric":
            scales = [scales[1], scales[2], scales[0]]
        fine = solid_angle(desired, scales, 65536)
        coarse = solid_angle(desired, scales, 16384)
        count = 0
        for _ in range(draws):
            z = rng.uniform(-1, 1)
            phi = rng.uniform(0, 2 * math.pi)
            planar = (1 - z * z) * (scales[0] * math.cos(phi)**2 + scales[1] * math.sin(phi)**2)
            count += planar + scales[2] * z * z <= desired
        error = abs(count / draws - fine)
        se = math.sqrt(fine * (1 - fine) / draws)
        assert abs(fine - coarse) < 2e-5
        assert error < 4 * se + 1 / draws
        rows[label] = {
            "orientation": orientation, "solid_angle_fraction": fine,
            "midpoint_discretization_difference": abs(fine - coarse),
            "sample_fraction": count / draws, "sampling_standard_error": se,
        }
    u_final = math.sqrt(FINAL_SHEAR / (1 + FINAL_SHEAR))
    minimum_slope = (1 + 3 * W) / 2 + LAMBDA * u_final**2 / 2 - 2 * u_final
    assert minimum_slope > 0
    return {
        "w": W, "initial_shear": INITIAL_SHEAR, "final_shear": FINAL_SHEAR,
        "band": BAND, "lower_log_crossing_slope": minimum_slope,
        "initial_shear_threshold": {
            "all_orientations_and_directions": limiting_initial_shear(-2),
            "mean_background": limiting_initial_shear(0),
            "any_orientation_and_direction": limiting_initial_shear(2),
        },
        "draws_per_orientation": draws, "uniform_comoving_direction": rows,
    }


if __name__ == "__main__":
    print(json.dumps(verify_directions(), indent=2, allow_nan=False))
