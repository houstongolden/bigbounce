"""Compare earlier-start cubic transport archives without replaying the integrations."""
import argparse
import json
import math
from pathlib import Path

CASES = {(clock, factor) for clock in (-6.5, -8.) for factor in (.8, .82)}


def index(rows, expected, label, *, partial=False):
    indexed = {(row["clock"], row["factor"]): row for row in rows}
    valid = set(indexed) <= expected if partial else set(indexed) == expected
    if not valid or len(indexed) != len(rows):
        raise ValueError(f"{label} has an unexpected or duplicated case")
    if any(row["theta"] != 1.88 or not math.isfinite(row["total"]) for row in rows):
        raise ValueError(f"{label} has an unexpected phase or nonfinite coefficient")
    return indexed


def compare(archive, particular, original):
    reference = [row for row in archive["verification"] if "total" in row and row["name"] == "resonant"
                 and row["theta"] == 1.88 and row["clock"] == -8. and row["rtol"] == 3e-11]
    pinned = index(reference, {case for case in CASES if case[0] == -8.}, "pinned tolerance")
    original = index(original, CASES, "original form", partial=True)
    particular = index(particular, CASES, "particular form")
    comparisons = []
    for case in sorted(CASES):
        alt = particular[case]["total"]
        direct = original[case]["total"] if case in original else None
        tight = pinned[case]["total"] if case in pinned else None
        comparisons.append({"clock": case[0], "factor": case[1], "theta": 1.88,
                            "particular": alt, "original": direct, "pinned_tight": tight,
                            "abs_delta_from_original": abs(alt - direct) if direct is not None else None,
                            "abs_delta_from_pinned": abs(alt - tight) if tight is not None else None})
    return {"completed_original_cases": len(original), "completed_particular_cases": len(particular),
            "comparisons": comparisons}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("reference", "particular", "original"):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    result = compare(json.loads(args.reference.read_text()), json.loads(args.particular.read_text()),
                     [json.loads(line) for line in args.original.read_text().splitlines()])
    print(json.dumps(result, indent=2, allow_nan=False))
