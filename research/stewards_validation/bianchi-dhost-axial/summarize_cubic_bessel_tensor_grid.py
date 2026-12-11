"""Fit and validate a two-start phase grid with an independent held-out phase."""

import argparse
import json
from pathlib import Path

from cubic_boundary_root_margin import nearest_repeated_root
from cubic_incoming_cutoff import CALIBRATION, fit_basis, projective_roots
from summarize_cubic_exterior_boundary import peak, values


def analyze(rows, held_out):
    factor = rows[0]["factor"]
    assert len(rows) == 10 and all(row["factor"] == factor and row["rtol"] == 3e-9 for row in rows)
    maps = []
    curves = []
    for clock in (-6.5, -8.):
        measured = [row for row in rows if row["clock"] == clock]
        assert tuple(row["theta"] for row in measured) == (*CALIBRATION, held_out)
        basis = fit_basis([row["exit"] for row in measured[:-1]])
        check = measured[-1]["exit"]
        predicted = float(values(basis, held_out))
        assert abs(predicted-check) < max(3e-3, 1e-6*peak(basis))
        curves.append(basis)
        roots = projective_roots(basis)
        assert max(abs(values(basis, angle)) for angle in roots) < 1e-9*peak(basis)
        maps.append({
            "clock": clock,
            "basis": basis.tolist(),
            "peak": peak(basis),
            "roots": roots,
            "held_out_phase": held_out,
            "held_out_fit": predicted,
            "held_out_direct": check,
            "held_out_absolute_error": abs(predicted-check),
            "repeated_root_margin": nearest_repeated_root(basis)["rms_coefficient_distance"],
        })
    return {"factor": factor, "maps": maps, "between_start_gap": peak(curves[1]-curves[0])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rows", type=Path)
    parser.add_argument("held_out_phase", type=float)
    args = parser.parse_args()
    data = [json.loads(line) for line in args.rows.read_text().splitlines()]
    print(json.dumps(analyze(data, args.held_out_phase), indent=2, allow_nan=False))
