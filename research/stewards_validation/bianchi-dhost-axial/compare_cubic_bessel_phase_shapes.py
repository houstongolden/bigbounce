"""Compare phase-aligned shapes and their distance to a repeated zero."""

import argparse
import json
import math
from pathlib import Path

import numpy as np

from cubic_boundary_root_margin import nearest_repeated_root


def normalized_shape(basis):
    margin = nearest_repeated_root(np.array(basis))
    a, b, c, d = margin["harmonic_coefficients"]
    first = math.hypot(a, b)
    assert first > 0
    phase = math.atan2(b, a)
    cosine, sine = math.cos(3*phase), math.sin(3*phase)
    rotated = np.array([first, 0., c*cosine + d*sine, d*cosine - c*sine])
    return phase, rotated/np.linalg.norm(rotated), margin["rms_coefficient_distance"]


def compare(phase_maps):
    cases = []
    for result in sorted(phase_maps, key=lambda item: item["factor"]):
        for row in result["maps"]:
            if "exact_seed_basis" in row:
                basis, roots = row["exact_seed_basis"], row["exact_seed_roots"]
            else:
                basis, roots = row["basis"], row["roots"]
            phase, coefficients, margin = normalized_shape(basis)
            cases.append({
                "factor": result["factor"],
                "clock": row["clock"],
                "first_harmonic_phase_radians": phase,
                "normalized_aligned_harmonics": coefficients.tolist(),
                "relative_repeated_root_margin": margin,
                "roots_radians": roots,
            })
    reference = next(row for row in cases if row["factor"] == .80 and row["clock"] == -6.5)
    for row in cases:
        difference = np.subtract(row["normalized_aligned_harmonics"], reference["normalized_aligned_harmonics"])
        row["distance_from_reference"] = float(np.linalg.norm(difference))
    furthest = max(row["distance_from_reference"] for row in cases)
    interpolation_allowance = reference["relative_repeated_root_margin"] - furthest
    if interpolation_allowance > 0:
        assert all(len(row["roots_radians"]) == len(reference["roots_radians"]) for row in cases)
    return {
        "reference": {"factor": reference["factor"], "clock": reference["clock"],
                      "relative_repeated_root_margin": reference["relative_repeated_root_margin"]},
        "furthest_sample_distance": furthest,
        "remaining_rms_allowance_above_convex_hull": float(max(0., interpolation_allowance)),
        "samples": cases,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase_maps", type=Path, nargs="+")
    args = parser.parse_args()
    print(json.dumps(compare([json.loads(path.read_text()) for path in args.phase_maps]),
                     indent=2, allow_nan=False))
