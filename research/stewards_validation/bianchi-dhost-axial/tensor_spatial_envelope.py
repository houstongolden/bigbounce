"""Evaluate the full spatial correction from pinned outgoing phase coefficients."""

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from numpy.polynomial import Polynomial


def spatial_peak(fundamental, third):
    linear = fundamental - 3 * third
    position = -linear / (12 * third) if third else -1
    candidates = [1.0]
    if 0 < position < 1:
        candidates.append(math.sqrt(position))
    cosine = max(candidates, key=lambda z: abs(linear * z + 4 * third * z**3))
    return abs(linear * cosine + 4 * third * cosine**3), math.acos(cosine)


def real_angles(polynomial):
    return [math.atan(root.real) for root in polynomial.roots() if abs(root.imag) < 1e-9]


def analyse(case):
    coefficients = np.asarray(case["coefficients"])[:, :2]
    scale = float(np.max(abs(coefficients)))
    first, third = (Polynomial(column / scale) for column in coefficients.T)
    t = Polynomial([0, 1])
    denominator = 1 + t*t
    linear = first - 3 * third
    antinode = first + third
    antinode_stationary = denominator * antinode.deriv() - 3 * t * antinode
    interior_stationary = (
        denominator * (3 * linear.deriv() * third - linear * third.deriv())
        - 6 * t * linear * third
    )
    phases = [0, math.pi / 2]
    for polynomial in (antinode_stationary, interior_stationary, linear, third, linear + 12 * third):
        phases.extend(real_angles(polynomial))

    def evaluate(theta):
        x, y = math.cos(theta), math.sin(theta)
        a1, a3 = np.array([x**3, x*x*y, x*y*y, y**3]) @ coefficients
        peak, position = spatial_peak(a1, a3)
        return {
            "incoming_phase_over_pi": theta / math.pi,
            "outgoing_position_over_pi": position / math.pi,
            "fundamental": float(a1),
            "third_harmonic": float(a3),
            "antinode": float(a1 + a3),
            "rms": math.hypot(a1, a3) / math.sqrt(2),
            "peak": peak,
        }

    maximum = max(map(evaluate, phases), key=lambda row: row["peak"])
    # Independently sample the original trigonometric expression over the torus.
    grid = np.linspace(0, np.pi, 4097)
    position = np.linspace(0, np.pi, 2049)
    x, y = np.cos(grid), np.sin(grid)
    amplitudes = np.array([x**3, x*x*y, x*y*y, y**3]).T @ coefficients
    maximum_grid = 0.0
    for batch in np.array_split(amplitudes, 32):
        field = batch[:, 0, None] * np.cos(position) + batch[:, 1, None] * np.cos(3 * position)
        maximum_grid = max(maximum_grid, float(np.max(abs(field))))
    assert abs(maximum_grid - maximum["peak"]) < 1e-5 * maximum["peak"]

    antinode_max = abs(case["outgoing_antinode_maximum"]["coefficient"])
    return {
        "entry_ratio": case["entry_ratio"],
        "spatial_maximum": maximum,
        "zero_incoming_velocity": evaluate(0),
        "phase_envelope_ratio_to_antinode": maximum["peak"] / antinode_max,
        "peak_relative_grid_difference": abs(maximum_grid - maximum["peak"]) / maximum["peak"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase_input", type=Path)
    args = parser.parse_args()
    raw = args.phase_input.read_bytes()
    source = json.loads(raw)
    assert source["observables"][:2] == ["fundamental_amplitude", "third_harmonic_amplitude"]
    assert source["basis_columns"] == ["x^3", "x^2 y", "x y^2", "y^3"]
    print(json.dumps({
        "phase_input_sha256": hashlib.sha256(raw).hexdigest(),
        "incoming_shear_fraction": source["incoming_shear_fraction"],
        "cases": [analyse(case) for case in source["cases"]],
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
