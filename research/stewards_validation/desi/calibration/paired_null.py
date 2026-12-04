"""Summarize paired null fits under a fixed center. Uses precomputed fits only."""
import argparse
import csv
import math
import statistics


def read_pairs(path):
    paired = {}
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != ["realization", "high", "low"]:
            raise ValueError("expected columns realization,high,low")
        for row in reader:
            name = row["realization"].strip()
            if not name or name in paired:
                raise ValueError(f"empty or duplicate realization ID: {name!r}")
            high, low = float(row["high"]), float(row["low"])
            difference = high - low
            if not all(map(math.isfinite, (high, low, difference))):
                raise ValueError(f"invalid fit in {name}")
            paired[name] = difference
    if len(paired) < 2:
        raise ValueError("at least two distinct paired fits are required")
    return paired


def summarize(development, heldout, expected_ids, observed):
    if development.keys() & heldout.keys():
        raise ValueError("development and holdout overlap")
    if set(heldout) != expected_ids:
        raise ValueError("holdout realization IDs differ from the locked list")
    if not math.isfinite(observed):
        raise ValueError("observed difference must be finite")
    center = statistics.mean(development.values())
    distance = abs(observed - center)
    hits = sum(abs(value - center) >= distance for value in heldout.values())
    n = len(heldout)
    return dict(development_center=center, heldout_count=n,
                paired_null_sd=statistics.stdev(heldout.values()), exceedances=hits,
                two_sided_rank_p=(hits + 1) / (n + 1), minimum_rank_p=1 / (n + 1))


if __name__ == "__main__":
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("development")
    parser.add_argument("heldout")
    parser.add_argument("locked_ids", help="one prespecified holdout realization per line")
    parser.add_argument("observed", type=float, help="observed high minus low")
    args = parser.parse_args()
    ids = Path(args.locked_ids).read_text().splitlines()
    if not all(ids) or len(ids) != len(set(ids)):
        parser.error("locked list contains an empty or repeated ID")
    print(json.dumps(summarize(read_pairs(args.development), read_pairs(args.heldout),
                               set(ids), args.observed), indent=2, allow_nan=False))
