"""Compare a replay of a pinned published EZmock 1 development bank."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from intake import require
from verify_banks import verify_raw

REFERENCES = {
    "south": (2026121201, "1f56c9295ebb799c355d0a3b6b7be87968eec9823af5bed4213103384a688a92"),
    "north": (2026121301, "2122f14872a2a64ee972bd2d898685efbd29b8862f87c4b229ea5623599091df"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("published", "replayed", "completion"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--cap", choices=REFERENCES, default="south")
    args = parser.parse_args()
    seed, published_sha = REFERENCES[args.cap]
    old_bytes = args.published.read_bytes()
    new_bytes = args.replayed.read_bytes()
    completion = json.loads(args.completion.read_bytes())
    require(completion["seed"] == seed and completion["cap"] == args.cap, "Wrong replay identity")
    new_sha = completion["raw_sha256"]
    old_mean, old_density = verify_raw(old_bytes, published_sha, seed, args.cap, set())
    new_mean, new_density = verify_raw(new_bytes, new_sha, seed, args.cap, set())
    old, new = json.loads(old_bytes), json.loads(new_bytes)
    require(old["fingerprints"] == new["fingerprints"] and
            old_density == new_density == completion["input_density_sha256"], "Draws or density inputs changed")
    old_points, new_points = (list(itertools.chain.from_iterable(
        cell for row in bank["counts_minus_fkp_points"] for cell in row
    )) for bank in (old, new))
    maximum = max(abs(a - b) for a, b in zip(old_points, new_points, strict=True))
    require(maximum < 1e-9, "Replay shell cells differ")
    print(json.dumps({
        "scope": f"Released EZmock 1 {args.cap.title()} development replay",
        "seed": seed, "cell_count": len(old_points), "matching_draw_fingerprints": 80,
        "max_shell_cell_absolute_difference": maximum,
        "shell9_prefix_means": {"published": old_mean, "replayed": new_mean},
        "closure": {"native_error": new["native_error"], "bilinear_error": new["closure_error"]},
        "runtime_wall_seconds": completion["wall_seconds"],
        "published_raw_sha256": published_sha,
        "replayed_raw_sha256": hashlib.sha256(new_bytes).hexdigest(),
        "input_manifest_sha256": completion["input_manifest_sha256"],
        "painter_bundle_sha256": completion["painter_bundle_sha256"],
    }, indent=2))


if __name__ == "__main__":
    main()
