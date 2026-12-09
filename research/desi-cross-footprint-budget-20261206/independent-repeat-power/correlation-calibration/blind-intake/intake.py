"""Verify DESI development intake metadata and allocate a blinded pilot."""
import argparse
import hashlib
import hmac
import json
import os
import re
from pathlib import Path

SCHEMA = "desi-crossed-paint-pilot-v1"
SEED_NAMESPACE = "desi-crossed-painter-root-seed"
CAPS = ("north", "south")
MOCKS = 8
BATCHES = 2
BANKS_PER_CAP = 10
TOTAL = MOCKS * BATCHES * len(CAPS) * BANKS_PER_CAP
MAX_SEED = 2**32 - 1


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def distinct_json_members(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate JSON field in a pinned input")
    return result


def read_pinned(path, expected):
    require(digest(expected), "Expected a lowercase SHA-256 input pin")
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected, "Pinned metadata digest mismatch")
    return json.loads(raw, object_pairs_hook=distinct_json_members)


def identities(values, name):
    require(isinstance(values, list) and values, f"Missing {name} manifest entries")
    require(all(type(value) is int and 0 <= value <= MAX_SEED for value in values),
            f"Invalid {name} identifier")
    require(len(set(values)) == len(values), f"Repeated {name} identifier")
    return set(values)


def allocate(inventory, reserve, history, seed_start, key, input_pins):
    family = inventory["family"]
    require(isinstance(family, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", family),
            "Invalid realization family")
    require(reserve["family"] == family, "Reserve metadata covers a different realization family")
    rows = inventory["development"]
    require(isinstance(rows, list) and len(rows) == MOCKS, "Expected eight eligible development mocks")
    development = identities([row["realization"] for row in rows], "development realization")
    excluded = identities(reserve["realizations"], "reserved realization")
    require(not development.intersection(excluded), "Development and reserve overlap")

    data_digests, manifest_digests = set(), set()
    for row in rows:
        require(set(row["caps"]) == set(CAPS), "Each realization must contain both caps")
        for cap in CAPS:
            metadata = row["caps"][cap]
            require(set(metadata) == {"catalog_sha256", "input_manifest_sha256"},
                    "Unexpected cap metadata fields")
            catalog_hash = metadata["catalog_sha256"]
            manifest_hash = metadata["input_manifest_sha256"]
            require(digest(catalog_hash) and digest(manifest_hash), "Invalid cap digest")
            require(catalog_hash not in data_digests and manifest_hash not in manifest_digests,
                    "Repeated cap catalogue or input-manifest digest")
            data_digests.add(catalog_hash)
            manifest_digests.add(manifest_hash)

    require(history["namespace"] == SEED_NAMESPACE, "Historical seed namespace mismatch")
    prior = identities(history["seeds"], "historical seed")
    require(type(seed_start) is int and 0 <= seed_start <= MAX_SEED - TOTAL + 1, "Invalid seed interval")
    seeds = range(seed_start, seed_start + TOTAL)
    require(not prior.intersection(seeds), "Pilot seed interval overlaps historical allocations")
    require(len(key) == 32, "Expected a private 32-byte custody key")

    def order(row):
        message = encode([SCHEMA, "label-order", family, input_pins["inventory"], row["realization"]])
        return hmac.digest(key, message, "sha256")

    work = []
    for index, row in enumerate(sorted(rows, key=order), 1):
        for batch in range(1, BATCHES + 1):
            for cap in CAPS:
                for bank in range(1, BANKS_PER_CAP + 1):
                    work.append({
                        "label": f"blind-{index:02d}", "batch": batch, "cap": cap, "bank": bank,
                        "seed": seeds[len(work)], "realization": row["realization"], **row["caps"][cap],
                    })
    private = {"schema": SCHEMA, "family": family, "input_pins": input_pins, "work_items": work}
    public = {
        "schema": SCHEMA, "scope": "Metadata allocation only",
        "mock_labels": [f"blind-{index:02d}" for index in range(1, MOCKS + 1)],
        "batch_count": BATCHES, "caps": list(CAPS), "banks_per_cap_per_batch": BANKS_PER_CAP,
        "work_item_count": len(work),
        "commitment": hmac.digest(key, encode([SCHEMA, "private-worklist", private]), "sha256").hex(),
    }
    return private, public


def main():
    from eligibility import check_inventory, load_permit

    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inventory", "reserve", "history"):
        parser.add_argument(f"--{name}", type=Path, required=True)
        parser.add_argument(f"--{name}-sha256", required=True)
    parser.add_argument("--seed-start", type=int, required=True)
    parser.add_argument("--custody-key", type=Path, required=True)
    parser.add_argument("--eligibility", type=Path, required=True)
    parser.add_argument("--requests-dir", type=Path, required=True)
    parser.add_argument("--cap-manifests-dir", type=Path, required=True)
    parser.add_argument("--private-out", type=Path, required=True)
    args = parser.parse_args()
    try:
        names = ("inventory", "reserve", "history")
        pins = {name: getattr(args, f"{name}_sha256") for name in names}
        inventory, reserve, history = [read_pinned(getattr(args, name), pins[name]) for name in names]
        key = args.custody_key.read_bytes()
        permit = load_permit(args.eligibility, key)
        check_inventory(inventory, permit, pins["reserve"], args.requests_dir, args.cap_manifests_dir)
        pins["eligibility"] = permit["commitment"]
        private, public = allocate(inventory, reserve, history, args.seed_start, key, pins)
        payload = encode(private) + b"\n"
        fd = os.open(args.private_out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as file:
            file.write(payload)
        print(json.dumps(public, indent=2))
    except ValueError as err:
        parser.exit(2, f"Intake rejected: {err}\n")
    except (KeyError, TypeError, OSError):
        parser.exit(2, "Intake rejected: malformed input or inaccessible file\n")


if __name__ == "__main__":
    main()
