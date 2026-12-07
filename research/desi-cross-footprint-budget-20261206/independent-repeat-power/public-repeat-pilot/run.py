"""Run the four preregistered public-mock repeat paints."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np

SEEDS = tuple(range(2026121121, 2026121125))


def read(path):
    return json.loads(path.read_bytes())


def include_bank(data, seen, seed=None):
    ids = set(sum(data["fingerprints"], []))
    if len(ids) != 80 or ids & seen:
        raise ValueError("Repeated public draw or unexpected draw count")
    if seed is not None:
        cells = np.asarray(data["counts_minus_fkp_points"])
        if (data["seed"] != seed or data["region"] != "SGC_high" or
            cells.shape != (48, 32, 9) or not np.isfinite(cells).all() or
            max(data["native_error"], data["closure_error"]) >= 1e-9):
            raise ValueError("Public paint failed its seed, shape, footprint, or closure gate")
    seen.update(ids)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("bundle", "archive", "catalog", "manifest", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    bundle = args.bundle
    painter = bundle/"painter"
    archive = bundle/"archive"

    sys.path[:0] = [str(p) for p in (archive, painter, painter/"radial", painter/"native")]
    import fresh

    seen = set()
    public_files = [archive/f"result-{cap}.json" for cap in ("NGC", "SGC")]
    for trial in range(1, 8):
        for cap in ("NGC", "SGC"):
            folder = args.archive/f"trial-{trial:02d}"
            path = folder/f"raw-{cap}.json"
            assert hashlib.sha256(path.read_bytes()).hexdigest() == read(folder/f"{cap}-gates.json")["raw_sha256"]
            public_files.append(path)
    for path in public_files:
        include_bank(read(path), seen)

    args.output.mkdir(parents=True, exist_ok=True)
    for seed in SEEDS:
        record = args.output/f"bank-{seed}.json"
        raw = args.output/f"raw-{seed}.json"
        if record.exists():
            receipt = read(record)
            assert hashlib.sha256(raw.read_bytes()).hexdigest() == receipt["sha256"]
            include_bank(read(raw), seen, seed)
            print(f"Retained verified bank {seed}", flush=True)
            continue
        scratch = args.output/f"work-{seed}"
        scratch.mkdir()
        prior = scratch/"fingerprints.json"
        prior.write_text(json.dumps({"fingerprints":[sorted(seen)]}))
        working = scratch/"raw.json"
        fresh.SEEDS["SGC"] = seed
        started = time.monotonic()
        print(f"Starting public South bank {seed}", flush=True)
        fresh.execute(argparse.Namespace(
            cap="SGC", catalog=args.catalog, manifest=args.manifest, meshes=painter/"meshes.json",
            reference=painter/"radial", pilot=painter/"pilot-result.json", pilot_design=painter/"design-result.json",
            north=archive/"north-design.json", south=archive/"south-design.json", design=archive/"design.json",
            other=prior, output=working,
        ))
        elapsed = time.monotonic() - started
        data = read(working)
        include_bank(data, seen, seed)
        if raw.exists():
            raise FileExistsError(raw)
        working.rename(raw)
        receipt = {
            "seed": seed, "sha256": hashlib.sha256(raw.read_bytes()).hexdigest(),
            "wall_seconds": elapsed, "paint_loop_seconds": sum(sum(v) for v in data["per_draw_seconds"]),
            "distinct_digests_after": len(seen),
        }
        with record.open("x") as output:
            json.dump(receipt, output, indent=2)
        print(json.dumps(receipt), flush=True)


if __name__ == "__main__":
    main()
