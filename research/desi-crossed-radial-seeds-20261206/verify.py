"""Independently reduce fixed-mock outputs with standard-library arithmetic."""
import argparse
from itertools import combinations
import json
import math
from pathlib import Path
from statistics import mean, variance


def verify(data, summary):
    values = data["crossed_percent_native_peak"]
    tested = 0
    for term, surface in enumerate(values):
        n, m = len(surface), len(surface[0])
        for k in range(len(surface[0][0])):
            x = [[cell[k] for cell in row] for row in surface]
            mu = mean(v for row in x for v in row)
            sr = variance(mean(row) for row in x)
            sc = variance(mean(col) for col in zip(*x, strict=True))
            # A double difference cancels both main effects. The mean of
            # its square over distinct 2-by-2 cells is four times the interaction variance.
            difference = mean((x[i][j]-x[i][l]-x[h][j]+x[h][l])**2
                              for i,h in combinations(range(n),2)
                              for j,l in combinations(range(m),2)) / 4
            assert math.isclose(mu, summary["crossed_mean"][term][k], rel_tol=1e-12, abs_tol=1e-12)
            wanted = [(sr-difference/m)/n, (sc-difference/n)/m, difference/(n*m)]
            for comp, value in enumerate(wanted):
                seen = summary["mean_variance_components_signed"][comp][term][k]
                assert math.isclose(value, seen, rel_tol=1e-10, abs_tol=1e-11), (term,k,comp,value,seen)
            tested += 1
    return {"independently_reduced_term_shells": tested, "crossed_mean_and_all_components_match": True,
            "native_and_original_draw_replay": max(data[k] for k in ("baseline_error","diagonal_error","closure_error","bilinear_error")) < 1e-9}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("summary", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = verify(json.loads(args.raw.read_text()), json.loads(args.summary.read_text()))
    args.output.write_text(json.dumps(result, indent=2) + "\n")
