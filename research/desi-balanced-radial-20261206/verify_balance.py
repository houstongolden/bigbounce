"""Recompute shell statistics and cap-wide redshift balance from archived data."""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path

from reduce import ARMS, FACTORS, reduce, write_json

K = .007090285099937927
REGION = "SGC_low"


def worst_tv(summary):
    return max(measure["max_tv"]
               for tracers in summary["cap_draw_deviations"].values()
               for tracer in tracers for factor in tracer.values() for measure in factor.values())


def measure_bounds(data):
    output = {}
    for cap, models in data["model"].items():
        output[cap] = []
        sides = [data["regions"][f"{cap}_{region}"] for region in ("low", "high")]
        for tracer, model in enumerate(models):
            weights = [side["bounds"][tracer]["weight"] for side in sides]
            bound = math.fsum(side["bounds"][tracer]["sum_group_maxima"] for side in sides) / math.fsum(weights)
            max_residual = max(fit["row_error"] * len(model["groups"]) + 60 * fit["column_error"]
                               for fit in model["fits"].values())
            cdf_bound = bound + max_residual
            tv_bound = min(1, 59 * cdf_bound)
            max_cdf, max_tv = 0., 0.
            for (factor, arm), pair in itertools.product(
                    itertools.product(FACTORS, ARMS),
                    zip(*(side["draws"] for side in sides), strict=True)):
                actual = [side[factor][arm]["weighted_redshift_mass"][tracer] for side in pair]
                expected = model["fits"][arm]["target"]
                pooled = (math.fsum(v*w for v,w in zip(bins,weights,strict=True))/math.fsum(weights)
                          for bins in zip(*actual, strict=True))
                errors = [p-t for p,t in zip(pooled,expected,strict=True)]
                max_cdf = max(max_cdf, *(abs(x) for x in itertools.accumulate(errors)))
                max_tv = max(max_tv, math.fsum(abs(x) for x in errors)/2)
            assert max_cdf <= cdf_bound + 3e-11 and max_tv <= tv_bound + 3e-11
            output[cap].append({"cdf_bound": cdf_bound,"max_cdf":max_cdf,
                                "tv_bound":tv_bound,"max_tv":max_tv})
    return output


def compare(current, previous):
    previous_tv = worst_tv(previous)
    now_tv = worst_tv(current)
    old = next(row for row in previous["regions"][REGION]["shells"] if abs(row["k"] - K) < 1e-12)
    new = next(row for row in current["regions"][REGION]["shells"] if abs(row["k"] - K) < 1e-12)
    assert old["difference"] != 0
    strength = new["difference"] / old["difference"]
    ratio = previous_tv / now_tv
    return {"region": REGION, "k": K, "original_interaction": old["difference"],
            "original_sem": old["sem"], "balanced_interaction": new["difference"],
            "balanced_sem": new["sem"], "retention_fraction": strength,
            "original_max_tv": previous_tv, "balanced_max_tv": now_tv,
            "tv_reduction_factor": ratio, "passes_primary": strength >= .75 and ratio >= 20}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("result", "previous_summary", "summary"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--verification", type=Path)
    args = parser.parse_args()
    raw = json.loads(args.result.read_text())
    prior_bytes = args.previous_summary.read_bytes()
    current = reduce(raw, seed=2026120617, fingerprint_key="quantile_sha256")
    current["bounds"] = measure_bounds(raw)
    current["primary"] = compare(current, json.loads(prior_bytes))
    current["previous_summary_sha256"] = hashlib.sha256(prior_bytes).hexdigest()
    if args.verification:
        if current != json.loads(args.summary.read_text()):
            raise SystemExit("The changed summary disagrees with the balanced archive.")
        write_json(args.verification, {"regions":4,"paired_shells":288,"cap_tracer_checks":4,
                                      "scope":"Re-reduce weighted redshift balance and all shell contrasts"})
    else:
        write_json(args.summary, current)
