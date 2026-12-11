"""Compare measured midpoint shapes with endpoint chords and the repeat-root margin."""

import argparse
import json
from pathlib import Path

import numpy as np


MIDPOINT_CHECKS = ((.78, .79, .80), (.82, .83, .84))


def analyze(report):
    allowance = report["remaining_rms_allowance_above_convex_hull"]
    assert allowance > 0
    samples = {
        (row["factor"], row["clock"]): np.array(row["normalized_aligned_harmonics"])
        for row in report["samples"]
    }
    clocks = sorted({clock for _, clock in samples}, reverse=True)
    ratios = sorted({factor for factor, _ in samples})
    widest_gap = max(np.diff(ratios))
    checks = []
    for left, midpoint, right in MIDPOINT_CHECKS:
        width = right - left
        assert np.isclose(midpoint, (left + right)/2)
        for clock in clocks:
            chord = (samples[left, clock] + samples[right, clock])/2
            residual = float(np.linalg.norm(samples[midpoint, clock] - chord))
            checks.append({
                "bracket": [left, right],
                "midpoint": midpoint,
                "clock": clock,
                "relative_rms_midpoint_residual": residual,
                "relative_rms_residual_fraction_of_allowance": residual/allowance,
                "minimum_curvature_implied_by_midpoint_residual": 8*residual/width**2,
            })
    return {
        "relative_rms_allowance": allowance,
        "widest_adjacent_sample_gap": float(widest_gap),
        "strict_curvature_upper_limit_sufficient_on_all_sample_brackets": float(8*allowance/widest_gap**2),
        "midpoint_checks": checks,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("aligned_shapes", type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(json.loads(args.aligned_shapes.read_text())), indent=2, allow_nan=False))
