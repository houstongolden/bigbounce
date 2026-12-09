"""Compare the two generated EZmock 1 cap manifests to the released references."""
import argparse
import hashlib
import json
import math
from pathlib import Path

from intake import read_pinned, require
from paint_work import bind_inputs

ARCHIVE_PIN = "65c47e7659e0b7bf98736e07ac1abc3bd018264bcbbe9b092f24a5a1af89e033"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "north", "south", "released"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    reference = read_pinned(args.released, ARCHIVE_PIN)
    results = {}
    for cap, region in (("north", "NGC_high"), ("south", "SGC_high")):
        path = getattr(args, cap)
        raw = path.read_bytes()
        payload = json.loads(raw)
        manifest_hash = hashlib.sha256(raw).hexdigest()
        job = {"realization": 1, "cap": cap, "input_manifest_sha256": manifest_hash,
               "catalog_sha256": payload["files"]["LRG_tracer"]["sha256"]}
        _, _, baseline, _ = bind_inputs(job, "released-ezmock1-replay-only", args.inputs.resolve(), path)
        archived = reference["regions"][region]["96"]
        require(baseline["mode_counts"] == archived["mode_counts"] and baseline["k"] == archived["k"]
                and baseline["alpha"] == archived["alpha"], "Released geometry or alpha changed")
        raw_delta = max(abs(a - b) for a, b in zip(baseline["baseline_raw"], archived["baseline_raw"], strict=True))
        relative = raw_delta / archived["baseline_peak"]
        require(relative < 1e-9 and math.isclose(baseline["native_normalization"], archived["native_normalization"],
                                                  rel_tol=1e-10), "Released baseline or normalization changed")
        results[cap] = {
            "baseline_manifest_sha256": manifest_hash,
            "native_baseline_peak_normalized_error": baseline["native_baseline_peak_normalized_error"],
            "archive_baseline_peak_normalized_error": relative,
            "archive_max_shell_difference": raw_delta,
            "native_normalization": baseline["native_normalization"],
            "alphas": baseline["alpha"],
        }
    print(json.dumps({"scope": "Released DESI EZmock 1 high latitude, 96 mesh", "shells_per_cap": 9,
                      "archive_sha256": ARCHIVE_PIN, "caps": results}, indent=2))


if __name__ == "__main__":
    main()
