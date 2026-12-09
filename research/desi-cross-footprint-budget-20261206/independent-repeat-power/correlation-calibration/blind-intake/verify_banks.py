"""Verify frozen paint work and derive the blinded shell-9 input."""
import argparse
import hashlib
import hmac
import json
import math
import statistics
from itertools import product
from pathlib import Path

from intake import BANKS_PER_CAP, BATCHES, CAPS, MAX_SEED, MOCKS, SCHEMA
from intake import digest, distinct_json_members, encode, read_pinned, require

REGIONS = dict(zip(CAPS, ("NGC_high", "SGC_high"), strict=True))
ALLOCATIONS = {"balanced": [32, 32], "matched_budget": [48, 24]}
GRID = [
    0.0031595919060049544, 0.005082925882647117, 0.007090285099937927,
    0.009080941777185977, 0.011055702375346097, 0.01305295257223894,
    0.015054090139709602, 0.017040994632410208, 0.019028303164540624,
]


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def read_private(path):
    require(path.is_file() and not path.is_symlink(), "Expected regular private archive file")
    return path.read_bytes()


def read_json(raw):
    return json.loads(raw, object_pairs_hook=distinct_json_members)


def shell_means(data):
    cells = data["counts_minus_fkp_points"]
    require(len(cells) == 48 and all(len(row) == 32 for row in cells), "Invalid tracer rectangle")
    require(all(len(cell) == len(GRID) and all(map(finite, cell)) for row in cells for cell in row),
            "Invalid shell values")
    return [
        math.fsum(cells[qso][lrg][8] for qso in range(n_qso) for lrg in range(n_lrg)) / (n_qso * n_lrg)
        for n_qso, n_lrg in (ALLOCATIONS["matched_budget"], ALLOCATIONS["balanced"])
    ]


def verify_raw(raw, raw_sha256, seed, cap, seen):
    require(hashlib.sha256(raw).hexdigest() == raw_sha256, "Raw bank digest mismatch")
    data = read_json(raw)
    require(type(data["seed"]) is int and data["seed"] == seed and data["region"] == REGIONS[cap],
            "Raw bank seed or footprint mismatch")
    require(data["tracers"] == ["QSO", "LRG"] and data["allocations"] == ALLOCATIONS
            and data["k_h_mpc"] == GRID, "Wrong tracer order, prefixes, or shell grid")
    require(all(finite(data[field]) and 0 <= data[field] < 1e-9
                for field in ("native_error", "closure_error")), "Native paint closure failed")
    axes = data["fingerprints"]
    require([len(axis) for axis in axes] == [48, 32] and all(digest(item) for axis in axes for item in axis),
            "Invalid draw fingerprint vector")
    fingerprints = set(axes[0] + axes[1])
    require(len(fingerprints) == 80 and not seen.intersection(fingerprints), "Draw fingerprint reused")
    means = shell_means(data)
    seen.update(fingerprints)
    return means, data["input_density_sha256"]


def ratio(pairs):
    challenger, reference = zip(*pairs, strict=True)
    challenger_sd, reference_sd = statistics.stdev(challenger), statistics.stdev(reference)
    require(0 < challenger_sd < math.inf and 0 < reference_sd < math.inf, "Degenerate batch sample SD")
    return math.log(challenger_sd) - math.log(reference_sd)


def check_worklist(worklist, public_receipt, key):
    require(len(key) == 32, "Invalid custody key")
    expected = hmac.digest(key, encode([SCHEMA, "private-worklist", worklist]), "sha256").hex()
    require(public_receipt["schema"] == worklist["schema"] == SCHEMA
            and hmac.compare_digest(public_receipt["commitment"], expected), "Worklist commitment mismatch")
    labels = [f"blind-{index:02d}" for index in range(1, MOCKS + 1)]
    rows = worklist["work_items"]
    expected_slots = list(product(labels, range(1, BATCHES + 1), CAPS, range(1, BANKS_PER_CAP + 1)))
    require([(r["label"], r["batch"], r["cap"], r["bank"]) for r in rows] == expected_slots,
            "Worklist does not match the frozen layout")
    seeds = {row["seed"] for row in rows}
    require(len(seeds) == len(rows) and all(type(seed) is int and 0 <= seed <= MAX_SEED for seed in seeds),
            "Invalid or repeated worklist seed")
    return expected, labels, rows, seeds


def check_completion(job, completion, painter, historical_pin):
    fields = ("label", "cap", "batch", "bank", "seed", "input_manifest_sha256", "catalog_sha256")
    require(all(completion[field] == job[field] for field in fields)
            and completion["painter_bundle_sha256"] == painter,
            "Completion does not match allocated job")
    require(completion.get("historical_fingerprints_sha256") == historical_pin,
            "Completion uses a different historical fingerprint ledger")
    require(digest(completion["raw_sha256"]), "Invalid raw bank digest")


def verify(worklist, public_receipt, key, completions, historical, archive, painter, *, historical_pin):
    require(digest(painter) and digest(historical_pin), "Invalid painter or historical ledger pin")
    expected, labels, rows, seeds = check_worklist(worklist, public_receipt, key)
    require(completions["schema"] == SCHEMA and completions["commitment"] == expected,
            "Completion index belongs to a different worklist")
    observed = completions["banks"]
    by_seed = {row["seed"]: row for row in observed}
    require(len(observed) == len(rows) and set(by_seed) == seeds
            and all(type(row["seed"]) is int for row in observed), "Missing, extra or duplicate completion")
    for job in rows:
        check_completion(job, by_seed[job["seed"]], painter, historical_pin)
    prior = historical["fingerprints"]
    require(isinstance(prior, list) and prior and all(digest(item) for item in prior),
            "Invalid historical fingerprints")
    seen = set(prior)
    require(len(prior) == len(seen), "Duplicate historical fingerprint")

    results = [{"label": label, "batches": [{} for _ in range(BATCHES)]} for label in labels]
    for index in range(0, len(rows), BANKS_PER_CAP):
        group = rows[index:index + BANKS_PER_CAP]
        hashes, means = [], []
        for job in group:
            completion = by_seed[job["seed"]]
            raw_hash = completion["raw_sha256"]
            bank_means, density_hashes = verify_raw(
                archive(job["seed"]), raw_hash, job["seed"], job["cap"], seen,
            )
            require(density_hashes == completion["input_density_sha256"], "Density input mismatch")
            hashes.append(raw_hash)
            means.append(bank_means)
        block = results[index // (BATCHES * len(CAPS) * BANKS_PER_CAP)]
        block["batches"][group[0]["batch"] - 1][group[0]["cap"]] = {
            "bank_sha256": hashes, "log_sd_ratio": ratio(means),
        }
    return {"shell": 9, "mocks": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("worklist", "receipt", "custody-key", "completions", "historical", "archive"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    for name in ("completions", "historical", "painter-bundle"):
        parser.add_argument(f"--{name}-sha256", required=True)
    args = parser.parse_args()

    def archive(seed):
        folder = args.archive / str(seed)
        require(not folder.is_symlink(), "Expected a regular bank directory")
        return read_private(folder / "raw.json")

    try:
        result = verify(
            read_json(read_private(args.worklist)), read_json(read_private(args.receipt)),
            read_private(args.custody_key), read_pinned(args.completions, args.completions_sha256),
            read_pinned(args.historical, args.historical_sha256), archive, args.painter_bundle_sha256,
            historical_pin=args.historical_sha256,
        )
        print(json.dumps(result, allow_nan=False, indent=2))
    except (ValueError, KeyError, TypeError, OSError, ArithmeticError):
        parser.exit(2, "Bank verification rejected: check private custody inputs and archive receipts\n")


if __name__ == "__main__":
    main()
