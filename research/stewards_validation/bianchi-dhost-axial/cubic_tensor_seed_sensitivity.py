"""Continue the recorded phase maps along the archived tensor-seed direction."""
import argparse
import json
from pathlib import Path

import numpy as np
from numpy.polynomial import Polynomial

from cubic_incoming_cutoff import projective_roots
from summarize_cubic_exterior_boundary import peak


def discriminant(a, b, c, d):
    """Discriminant of a x^3 + b x^2 y + c x y^2 + d y^3."""
    return b**2 * c**2 - 4*a*c**3 - 4*b**3*d - 27*a**2*d**2 + 18*a*b*c*d


def analyze_case(base, direction):
    # Scale lambda so both input coefficient vectors have comparable norms.
    scale = np.linalg.norm(base)
    step = scale / np.linalg.norm(direction)
    terms = [Polynomial([a / scale, b * step / scale]) for a, b in zip(base, direction)]
    polynomial = discriminant(*terms)
    real_roots = sorted(float(r.real) for r in polynomial.roots() if abs(r.imag) < 1e-9)
    assert all(abs(polynomial(r)) < 1e-9 for r in real_roots)

    between = [0.5*(left + right) for left, right in zip(real_roots, real_roots[1:])]
    probes = [real_roots[0] - 1, *between, real_roots[-1] + 1] if real_roots else [0.]
    intervals = []
    for i, probe in enumerate(probes):
        count = 3 if polynomial(probe) > 0 else 1
        direct = len(projective_roots(base + probe*step*direction))
        assert count == direct, (probe, count, direct)
        intervals.append({
            "lower": real_roots[i-1]*step if i else None,
            "upper": real_roots[i]*step if i < len(real_roots) else None,
            "probe": probe*step,
            "root_count": count,
        })
    # Confirm every recorded event changes the root count for this archive.
    assert all(left["root_count"] != right["root_count"] for left, right in zip(intervals, intervals[1:]))
    nearest = next(record for record in intervals
                   if (record["lower"] is None or record["lower"] < 0)
                   and (record["upper"] is None or record["upper"] > 0))
    assert nearest["root_count"] == len(projective_roots(base))
    return {
        "baseline_root_count": nearest["root_count"],
        "closest_negative_boundary": nearest["lower"],
        "closest_positive_boundary": nearest["upper"],
        "intervals": intervals,
    }


def analyze(records):
    maps = {(row["clock"], row["factor"], row["name"]): np.array(row["basis"]) for row in records}
    cases = []
    example_maps = []
    example_scale = 5e-5
    for factor in (0.8, 0.82):
        for clock in (-6.5, -8.):
            base = maps[clock, factor, "resonant"]
            direction = maps[clock, factor, "tensor_amplitude"] + maps[clock, factor, "tensor_momentum"]
            cases.append({"clock": clock, "factor": factor, **analyze_case(base, direction)})
            if factor == 0.8:
                example_maps.append(base + example_scale * direction)
    return {
        "cases": cases,
        "positive_example": {
            "factor": 0.8,
            "tensor_seed_scale": example_scale,
            "root_counts_at_shallow_and_earlier_start": [len(projective_roots(curve)) for curve in example_maps],
            "maximum_between_start_change": peak(example_maps[1] - example_maps[0]),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(json.loads(args.archive.read_text())["maps"]), indent=2, allow_nan=False))
