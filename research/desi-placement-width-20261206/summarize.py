"""Reduce width-control draws and verify the stored broad arm and closure."""
import json
import math
from pathlib import Path
import statistics
import sys

ARMS = ("0.0125", "0.05", "broad")


def summarize(result, prior):
    table = {}
    for region, row in result.items():
        mesh = prior["regions"][region]["96"]
        draws = row["draws"]
        scale = row["baseline_peak"]
        assert len(draws) == len(mesh["draws"]) == 8
        assert row["k"] == mesh["k"] and scale == mesh["baseline_peak"]
        for draw, old in zip(draws, mesh["draws"], strict=True):
            assert draw["broad"]["both"] == old["both"]
            for name in ARMS[:2]:
                arm = draw[name]
                for both, q, l, inter in zip(arm["both"], arm["qso_only"],
                                             arm["lrg_only"], arm["interaction"], strict=True):
                    assert abs(both - (q + l + inter))/scale < 1e-10
        stats = {}
        for name in ARMS:
            arm = [draw[name] for draw in draws]
            vectors = [[100 * value/scale for value in draw["both"]] for draw in arm]
            rms = [math.sqrt(statistics.fmean(x*x for x in cell)) for cell in zip(*vectors, strict=True)]
            stats[name] = dict(
                rms_pct=rms, peak_rms_pct=max(rms), max_abs_pct=max(abs(x) for v in vectors for x in v),
                median_draw_median_displacement_hmpc=[
                    statistics.median(x["moves"][i][0] for x in arm) for i in range(2)
                ],
                median_draw_p95_displacement_hmpc=[
                    statistics.median(x["moves"][i][1] for x in arm) for i in range(2)
                ],
            )
        broad_rms = stats["broad"]["rms_pct"]
        dominant = broad_rms.index(max(broad_rms))
        ratios = {name: 100*stats[name]["rms_pct"][dominant]/broad_rms[dominant] for name in ARMS[:2]}
        table[region] = dict(arms=stats, k_hmpc=row["k"], broad_peak_k_hmpc=row["k"][dominant],
                             percent_of_broad_rms_at_broad_peak=ratios)
    return table


if __name__ == "__main__":
    measurements, reference, output = map(Path, sys.argv[1:])
    summary = summarize(json.loads(measurements.read_text()), json.loads(reference.read_text()))
    output.write_text(json.dumps(summary, allow_nan=False, indent=2)+"\n")
