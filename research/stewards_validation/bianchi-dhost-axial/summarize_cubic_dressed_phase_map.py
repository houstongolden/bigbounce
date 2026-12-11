"""Compare dressed phase fits, held-out integrations and earlier scalar fits."""
import argparse
import json
import math
from pathlib import Path

import numpy as np

from cubic_boundary_root_margin import nearest_repeated_root
from cubic_incoming_cutoff import CALIBRATION, fit_basis, projective_roots
from summarize_cubic_exterior_boundary import peak, values

CLOCKS = (-6.5, -8.)


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def analyze(calibration, held_out, previous):
    factor = calibration[0]["factor"]
    assert all(row["factor"] == factor and row["rtol"] == 3e-9 for row in calibration)
    assert len(calibration) == len(CLOCKS) * len(CALIBRATION)
    assert len(held_out) == len(CLOCKS)
    assert held_out[0]["theta"] == held_out[1]["theta"] and held_out[0]["theta"] not in CALIBRATION
    assert all(row["factor"] == factor for row in held_out)
    fitted = []
    original = []
    maps = []
    for clock in CLOCKS:
        cases = [row for row in calibration if row["clock"] == clock]
        assert tuple(row["theta"] for row in cases) == CALIBRATION
        basis = fit_basis([row["exit"] for row in cases])
        fitted.append(basis)
        roots = projective_roots(basis)
        assert max(abs(values(basis, angle)) for angle in roots) < 1e-9 * peak(basis)
        check = next(row for row in held_out if row["clock"] == clock)
        predicted = float(values(basis, check["theta"]))
        error = abs(predicted - check["exit"])
        assert error < max(3e-3, 1e-6 * peak(basis)), (factor, clock, error)
        reference = next(row for row in previous["maps"]
                         if row["factor"] == factor and row["clock"] == clock and row["name"] == "resonant")
        previous_basis = np.array(reference["basis"])
        original.append(previous_basis)
        maps.append({
            "clock": clock,
            "basis": basis.tolist(),
            "peak": peak(basis),
            "roots": roots,
            "earlier_scalar_roots": projective_roots(previous_basis),
            "repeated_root_margin": nearest_repeated_root(basis)["rms_coefficient_distance"],
            "held_out_phase": check["theta"],
            "held_out_rtol": check["rtol"],
            "held_out_direct": check["exit"],
            "held_out_fit": predicted,
            "held_out_abs_error": error,
        })
    delta = fitted[1] - fitted[0]
    start_gap = peak(delta)
    numerical_gap = np.max(np.abs(values(delta, np.linspace(0, math.pi, 65537))))
    assert abs(start_gap - numerical_gap) < 1e-8 * max(start_gap, 1e-9)
    return {"factor": factor, "maps": maps, "maximum_between_start_change": start_gap,
            "earlier_scalar_maximum_between_start_change": peak(original[1] - original[0])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("previous", "calibration", "held_out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    report = analyze(rows(args.calibration), rows(args.held_out), json.loads(args.previous.read_text()))
    print(json.dumps(report, indent=2, allow_nan=False))
