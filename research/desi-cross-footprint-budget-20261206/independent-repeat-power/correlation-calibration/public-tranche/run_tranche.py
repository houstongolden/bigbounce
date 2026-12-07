"""Write one durable receipt per seed in the frozen public South tranche."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"public-repeat-pilot"))
from run import include_bank

SEEDS = tuple(range(2026121201,2026121241))
PILOT = tuple(range(2026121121,2026121125))


def read(path):
    return json.loads(path.read_bytes())


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def initial_lineage(history, pilot, archive):
    seen = set()
    for cap in ("NGC","SGC"):
        include_bank(read(archive/f"result-{cap}.json"),seen)
    for trial in range(1,8):
        for cap in ("NGC","SGC"):
            folder = history/f"trial-{trial:02d}"
            raw = folder/f"raw-{cap}.json"
            gate = read(folder/f"{cap}-gates.json")
            if gate["trial"] != trial or sha256(raw) != gate["raw_sha256"]:
                raise ValueError("A historical raw bank does not match its archived gate")
            include_bank(read(raw),seen)
    for seed in PILOT:
        raw = pilot/f"raw-{seed}.json"
        receipt = read(pilot/f"bank-{seed}.json")
        if seed != receipt["seed"] or sha256(raw) != receipt["sha256"]:
            raise ValueError("Public pilot receipt mismatch")
        include_bank(read(raw),seen,seed)
    if len(seen) != 1600:
        raise ValueError("Incorrect historical lineage size")
    return seen


def verify_bank(folder, seed, seen):
    receipt = read(folder/"receipt.json")
    raw = folder/"raw.json"
    if seed != receipt["seed"] or sha256(raw) != receipt["sha256"]:
        raise ValueError(f"Invalid committed bank {seed}")
    include_bank(read(raw),seen,seed)
    if receipt["lineage_count"] != len(seen):
        raise ValueError(f"Unexpected lineage count for {seed}")


def sync(path):
    fd = os.open(path,os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def run(args):
    painter = args.bundle/"painter"
    archive = args.bundle/"archive"
    sys.path[:0] = [str(p) for p in (archive,painter,painter/"radial",painter/"native")]
    import fresh

    seen = initial_lineage(args.history,args.pilot,archive)
    committed = sorted(int(path.name) for path in args.output.iterdir() if path.name.isdecimal())
    if committed != list(SEEDS[:len(committed)]):
        raise ValueError("Completed directories must match the frozen contiguous prefix")
    for seed in SEEDS:
        destination = args.output/str(seed)
        if destination.exists():
            verify_bank(destination,seed,seen)
            print(json.dumps({"verified_existing_seed":seed}),flush=True)
            continue

        stage = Path(tempfile.mkdtemp(prefix=f"attempt-{seed}-",dir=args.output))
        raw = stage/"raw.json"
        prior = stage/"prior.json"
        prior.write_text(json.dumps({"fingerprints":[sorted(seen)]}))
        fresh.SEEDS["SGC"] = seed
        print(json.dumps({"starting_seed":seed}),flush=True)
        start = time.monotonic()
        fresh.execute(argparse.Namespace(
            cap="SGC",catalog=args.catalog,manifest=args.manifest,meshes=painter/"meshes.json",
            reference=painter/"radial",pilot=painter/"pilot-result.json",pilot_design=painter/"design-result.json",
            north=archive/"north-design.json",south=archive/"south-design.json",design=archive/"design.json",
            other=prior,output=raw,
        ))
        elapsed = time.monotonic()-start
        data = read(raw)
        include_bank(data,seen,seed)
        paint = sum(sum(axis) for axis in data["per_draw_seconds"])
        if not 0 < paint < elapsed:
            raise ValueError(f"Invalid timing for seed {seed}")
        receipt = {
            "seed":seed,"sha256":sha256(raw),"wall_seconds":elapsed,"paint_loop_seconds":paint,
            "lineage_count":len(seen),"native_error":data["native_error"],"closure_error":data["closure_error"],
        }
        marker = stage/"receipt.json"
        with marker.open("x") as out:
            json.dump(receipt,out,indent=2,allow_nan=False)
        sync(raw)
        sync(marker)
        sync(stage)
        stage.rename(destination)
        sync(args.output)
        print(json.dumps({"completed_bank":receipt}),flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("bundle","history","pilot","catalog","manifest","output"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with (args.output/".writer.lock").open("a+") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        run(args)


if __name__ == "__main__":
    main()
