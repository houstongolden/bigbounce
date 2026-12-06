"""Recompute summaries and factorial closure from the archived raw paired draws."""
import argparse
import json
from math import isclose, sqrt
from pathlib import Path


def close(a, b, tolerance=2e-13):
    if not isclose(a, b, rel_tol=0, abs_tol=tolerance):
        raise ValueError(f"Mismatch {a} versus {b}")


def reduce(document):
    output = {}
    assert document["draws"] == 8
    assert len(document["regions"]) == 4
    for label, row in document["regions"].items():
        peak = row["baseline_peak"]
        local_peak = max(abs(x) for x in row["baseline_raw"])
        assert abs(local_peak / peak - 1) < 1e-9
        assert row["baseline_peak_normalized_error"] < 1e-9
        bins = len(row["k"])
        assert bins == 9 and len(row["draws"]) == document["draws"]
        max_closure = 0.
        for draw in row["draws"]:
            for a, b, c, total in zip(draw["qso_only"], draw["lrg_only"], draw["interaction"], draw["both"], strict=True):
                max_closure = max(max_closure, abs((a + b + c - total) / peak))
        assert max_closure < 1e-10
        rms = []
        interaction_rms = []
        maxima = []
        for i in range(bins):
            both = [draw["both"][i] / peak for draw in row["draws"]]
            inter = [draw["interaction"][i] / peak for draw in row["draws"]]
            rms.append(sqrt(sum(x**2 for x in both) / len(both)))
            interaction_rms.append(sqrt(sum(x**2 for x in inter) / len(inter)))
            maxima.append(max(map(abs, both)))
            close(rms[-1], row["both_rms_relative_to_baseline_peak"][i])
            close(interaction_rms[-1], row["interaction_rms_relative_to_baseline_peak"][i])
            close(maxima[-1], row["both_max_relative_to_baseline_peak"][i])
        output[label] = dict(
            k=row["k"], both_rms=rms, interaction_rms=interaction_rms, draw_maxima=maxima,
            rms_peak=max(rms), absolute_peak=max(maxima), interaction_rms_peak=max(interaction_rms),
            factorial_error=max_closure, native_error=row["baseline_peak_normalized_error"],
        )
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("placement", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = reduce(json.loads(args.placement.read_text()))
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
