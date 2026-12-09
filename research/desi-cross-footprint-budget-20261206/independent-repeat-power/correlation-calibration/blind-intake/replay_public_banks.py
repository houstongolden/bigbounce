"""Recheck the released EZmock 1 North and South shell-9 records."""
import argparse
import hashlib
import json
import math
from pathlib import Path

from intake import read_pinned, require
from verify_banks import ratio, verify_raw

REDUCTION_PINS = {
    "north": "b3a23d36cc1a725ee95f0c780caaded8876536b440d704afd8aa205cab90554a",
    "south": "0919bd5ff66205b8183303a5aaf1688d323c153b0d928f0363d0a853d5f45370",
}


def replay(root, reduction, cap, seen):
    record = read_pinned(reduction, REDUCTION_PINS[cap])
    rows = record["banks"]
    require(len(rows) == 40, "Expected forty published bank entries per cap")
    actual = []
    for row in rows:
        bank = root / str(row["seed"])
        receipt = (bank / "receipt.json").read_bytes()
        require(hashlib.sha256(receipt).hexdigest() == row["receipt_sha256"], "Published receipt mismatch")
        metadata = json.loads(receipt)
        require(metadata["sha256"] == row["raw_sha256"] and metadata["seed"] == row["seed"],
                "Released bank receipt mismatch")
        means, _ = verify_raw((bank / "raw.json").read_bytes(), row["raw_sha256"], row["seed"], cap, seen)
        actual.append(means)
        expected = row["prefix_means"]
        require(all(math.isclose(value, expected[key][8], rel_tol=1e-12, abs_tol=1e-10)
                    for value, key in zip(means, ("challenger_48_24", "reference_32_32"), strict=True)),
                "Published shell-9 mean disagrees")
    sd_ratio = math.exp(ratio(actual))
    expected_ratio = record["shells"][8]["challenger_to_reference_sd_ratio"]
    require(math.isclose(sd_ratio, expected_ratio, rel_tol=1e-12), "Released SD ratio disagrees")
    return {"banks": len(rows), "recomputed_sd_ratio": sd_ratio, "published_sd_ratio": expected_ratio}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for cap in REDUCTION_PINS:
        parser.add_argument(f"--{cap}-banks", type=Path, required=True)
        parser.add_argument(f"--{cap}-reduction", type=Path, required=True)
    args = parser.parse_args()
    seen = set()
    results = {}
    for cap in REDUCTION_PINS:
        results[cap] = replay(getattr(args, f"{cap}_banks"), getattr(args, f"{cap}_reduction"), cap, seen)
    print(json.dumps({"source": "Released EZmock 1", "shell": 9, "results": results,
                      "distinct_draw_fingerprints": len(seen)}, indent=2))


if __name__ == "__main__":
    main()
