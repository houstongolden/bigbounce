"""Curvature envelope for an anisotropic dust and negative-stiff-fluid bounce."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from numpy.polynomial import Polynomial

CASES = (0, .01, .1, .25, .5, .75, .9, .99)
CUTOFF_RATIOS = (1.25, 1.5, 2, 4)
E1 = np.array([1., -1., 0.]) / math.sqrt(2)
E2 = np.array([1., 1., -2.]) / math.sqrt(6)


def q_squared(fraction):
    return 8 * fraction / (3 * (1 - fraction))


def turning_curvature(fraction):
    remain = 1 - fraction
    return 1 / remain**2 + (8 / 3) * fraction / remain**3 + 4 * fraction**2 / remain**4


def envelope(fraction):
    """Maximum K / K_iso(0) over all orientations and proper times."""
    q2 = q_squared(fraction)
    numerator = Polynomial([
        4 / 3 + (4 / 3) * q2 + (3 / 4) * q2**2,
        8 * q2**1.5 / (3 * math.sqrt(6)),
        -8 / 9,
        0,
        20 / 27,
    ])
    stationary = (Polynomial([1, 0, 1]) * numerator.deriv() - Polynomial([0, 8]) * numerator).roots()
    times = [0.] + [float(root.real) for root in stationary if abs(root.imag) < 1e-9 and root.real > 0]
    time = max(times, key=lambda u: numerator(u) / (1 + u * u)**4)
    scale = 3 / (4 * (1 - fraction)**2)
    return float(scale * numerator(time) / (1 + time * time)**4), time


def orthonormal_curvature(u, q, fraction):
    """Direct computation using directional H and its proper time derivative."""
    denominator = 1 + u * u
    hubble = ((2 / 3) * u + q) / denominator
    derivative = ((2 / 3) * (1 - u * u) - 2 * u * q) / denominator**2
    time_space = np.sum((derivative + hubble * hubble)**2, axis=-1)
    space_space = sum((hubble[..., i] * hubble[..., j])**2 for i, j in ((0, 1), (0, 2), (1, 2)))
    return 3 * (time_space + space_space) / (4 * (1 - fraction)**2)


def independent_grid(fraction):
    angles = np.linspace(0, 2 * np.pi, 257)[:, None]
    q = math.sqrt(q_squared(fraction)) * (np.cos(angles) * E1 + np.sin(angles) * E2)
    times = np.linspace(0, 4, 4001)
    return float(np.max(orthonormal_curvature(times[:, None, None], q, fraction)))


def independent_trajectory():
    """Integrate Einstein evolution for A=B=M=1 in general shear orientation."""
    from scipy.integrate import solve_ivp

    fraction = .5
    remain = 1 - fraction
    shear = math.sqrt(2 * fraction) * (math.cos(.29) * E1 + math.sin(.29) * E2)
    t_b = 2 * math.sqrt(remain / 3)
    entry = -4 * t_b
    exit_time = 4 * t_b

    def exact(t):
        volume = remain + (3 / 4) * t * t
        hubble = (t / 2) / volume
        beta = shear[:, None] * (t_b / remain) * np.arctan(t / t_b)
        return volume, hubble, beta

    def rhs(_, state):
        volume, hubble = state[:2]
        return np.r_[3 * volume * hubble, -1 / (2 * volume) + remain / volume**2, shear / volume]

    volume, hubble, beta = exact(np.array([entry]))
    start = np.r_[volume[0], hubble[0], beta[:, 0]]
    solution = solve_ivp(rhs, (entry, exit_time), start, method="DOP853",
                         dense_output=True, rtol=1e-12, atol=1e-13)
    assert solution.success
    times = np.linspace(entry, exit_time, 129)
    expected_volume, expected_hubble, expected_beta = exact(times)
    trace = solution.sol(times)
    states_error = float(np.max(np.abs(trace - np.vstack((expected_volume, expected_hubble, expected_beta)))))
    assert states_error < 1e-9
    constraint = 3 * trace[1]**2 - 1 / trace[0] + remain / trace[0]**2
    assert np.max(np.abs(constraint)) < 1e-9

    def directional_scale(t):
        read = solution.sol(t)
        return np.cbrt(read[0]) * np.exp(read[2:])

    ratios = []
    for point in (0., .2 * t_b, -.2 * t_b):
        delta = .001 * t_b
        am2, am1, a0, ap1, ap2 = [directional_scale(point + factor * delta) for factor in (-2, -1, 0, 1, 2)]
        hubble = (am2 - 8 * am1 + 8 * ap1 - ap2) / (12 * delta * a0)
        acceleration = (-am2 + 16 * am1 - 30 * a0 + 16 * ap1 - ap2) / (12 * delta**2 * a0)
        derived = (4 / 3) * (np.sum(acceleration**2) + sum(
            (hubble[i] * hubble[j])**2 for i, j in ((0, 1), (0, 2), (1, 2))))
        expected = float(orthonormal_curvature(point / t_b, shear * t_b / remain, fraction))
        ratios.append(abs(derived - expected) / expected)
    assert max(ratios) < 3e-7
    return {"max_background_state_error": states_error,
            "max_friedmann_constraint_residual": float(np.max(np.abs(constraint))),
            "max_curvature_relative_error": float(max(ratios))}


def main():
    from scipy.optimize import brentq

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = []
    for fraction in CASES:
        peak, time = envelope(fraction)
        q = math.sqrt(q_squared(fraction)) * E2
        assert math.isclose(turning_curvature(fraction), orthonormal_curvature(0, q, fraction), rel_tol=1e-12)
        assert math.isclose(peak, orthonormal_curvature(time, q, fraction), rel_tol=1e-12)
        grid = independent_grid(fraction)
        discrepancy = abs(grid - peak) / peak
        assert grid <= peak * (1 + 1e-12) and discrepancy < 1e-4
        rows.append({"lambda": fraction, "curvature_at_volume_minimum": turning_curvature(fraction),
                     "peak_curvature": peak, "peak_time_over_bounce_time": time,
                     "grid_relative_discrepancy": discrepancy})
    limits = [{"cutoff_over_isotropic_curvature_scale": ratio,
               "max_shear_over_negative_stiff_amplitude": brentq(lambda x: envelope(x)[0] - ratio**4, 0, .999999)}
              for ratio in CUTOFF_RATIOS]
    result = {"scope": "homogeneous Bianchi I with dust and a negative stiff perfect fluid, no shear source",
              "normalization": "K/K_iso(0) at fixed dust and negative stiff amplitudes",
              "cases": rows, "cutoffs": limits, "independent_trajectory": independent_trajectory()}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    for row in rows:
        print(f"lambda {row['lambda']:<4}  peak K/K0 {row['peak_curvature']:10.4g}  "
              f"peak t/tB {row['peak_time_over_bounce_time']:.4f}")
    print(json.dumps(limits))


if __name__ == "__main__":
    main()
