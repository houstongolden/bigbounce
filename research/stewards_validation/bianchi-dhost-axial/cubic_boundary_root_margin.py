"""Measure the RMS coefficient distance from each phase curve to a repeated root."""

import argparse
import json
import math
from pathlib import Path

import numpy as np

from cubic_incoming_cutoff import CALIBRATION, fit_basis, projective_roots
from cubic_wavelength_map import events_between


def phase_rows(theta):
    return (
        np.array([np.cos(theta), np.sin(theta), np.cos(3 * theta), np.sin(3 * theta)]),
        np.array([-np.sin(theta), np.cos(theta), -3 * np.sin(3 * theta), 3 * np.cos(3 * theta)]),
    )


def nearest_repeated_root(basis):
    a, b, c, d = basis
    harmonic = np.array([3 * a + c, b + 3 * d, a - c, b - d]) / 4
    derivative = fit_basis([phase_rows(theta)[1] @ harmonic for theta in CALIBRATION])
    opposite = harmonic * [1, 1, -1, -1]
    balance = fit_basis([phase_rows(theta)[0] @ opposite for theta in CALIBRATION])
    candidates = [0.0, *projective_roots(derivative), *projective_roots(balance)]

    def projection(theta):
        phase, slope = phase_rows(theta)
        perturbation = -phase * (phase @ harmonic) / 2 - slope * (slope @ harmonic) / 10
        return np.linalg.norm(perturbation), perturbation

    theta = min(candidates, key=lambda angle: projection(angle)[0])
    distance, perturbation = projection(theta)
    phase, slope = phase_rows(theta)
    repeated = harmonic + perturbation
    norm = np.linalg.norm(harmonic)
    np.testing.assert_allclose(np.array([phase, slope]) @ repeated, 0, atol=1e-13 * norm)
    harmonic_squares = np.array([1, 1, 9, 9])
    curvature = (-phase * harmonic_squares) @ repeated
    multiplicity = 3 if abs(curvature) <= 1e-12 * norm else 2

    def root_count(coefficients):
        basis = fit_basis([phase_rows(angle)[0] @ coefficients for angle in CALIBRATION])
        return len(projective_roots(basis))

    radial_counts = [root_count(harmonic + scale * perturbation) for scale in (0.99, 1.01)]
    if multiplicity == 2:
        assert sorted(radial_counts) == [1, 3]
        slope_counts = None
    else:
        jerk = (-slope * harmonic_squares) @ repeated
        assert abs(jerk) > 1e-12 * norm
        offset = 1e-3 * norm * slope / np.linalg.norm(slope)
        slope_counts = [root_count(repeated + sign * offset) for sign in (-1, 1)]
        assert sorted(slope_counts) == [1, 3]
    phase, slope = phase_rows(np.linspace(0, math.pi, 32769))
    grid_distance = np.sqrt((harmonic @ phase)**2 / 2 + (harmonic @ slope)**2 / 10)
    assert distance <= grid_distance.min() * (1 + 1e-12)
    assert grid_distance.min() - distance < 2e-4 * np.linalg.norm(harmonic)
    return {
        "nearest_repeated_root_phase": theta,
        "multiplicity": multiplicity,
        "root_counts_at_99_and_101_percent_of_perturbation": radial_counts,
        "root_counts_for_signed_slope_perturbations_at_triple_root": slope_counts,
        "rms_coefficient_distance": float(distance / np.linalg.norm(harmonic)),
        "harmonic_coefficients": harmonic.tolist(),
        "nearest_perturbation": perturbation.tolist(),
    }


def scan(data):
    maps = [row for row in data["maps"] if row["name"] in ("abrupt", "ramp", "prepared", "resonant")]
    margins = [
        {**{key: row[key] for key in ("clock", "factor", "name", "roots")},
         **nearest_repeated_root(row["basis"])}
        for row in maps
    ]
    chords = []
    for factor in sorted({row["factor"] for row in maps}):
        for name in ("abrupt", "ramp", "prepared", "resonant"):
            near, far = (np.array(row["basis"]) for row in maps
                         if row["factor"] == factor and row["name"] == name)
            events, _ = events_between(near, far)
            chords.append({"factor": factor, "name": name, "events": events})
    return {"margins": margins, "endpoint_coefficient_chords": chords}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    args = parser.parse_args()
    print(json.dumps(scan(json.loads(args.data.read_text())), indent=2, allow_nan=False))
