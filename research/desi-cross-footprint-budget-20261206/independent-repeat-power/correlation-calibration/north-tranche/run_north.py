"""Commit the frozen public EZmock 1 North banks in seed order."""
import argparse
from contextlib import contextmanager
import fcntl
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import time

LANE = Path(__file__).resolve().parent
ROOT = LANE.parent
SOURCE = ROOT / "source/research/desi-cross-footprint-budget-20261206/independent-repeat-power"
SOUTH = SOURCE / "correlation-calibration/public-tranche"
BUNDLE = ROOT / "painter-replay"
ARCHIVE = BUNDLE / "archive"
CATALOG = ROOT.parent / "desi-custody-audit/released-lrg-mock1"
MANIFEST = CATALOG / "mock1-lrg-official.json"
SOUTH_BANKS = ROOT / "public-tranche-banks"
SOUTH_RESULT = ROOT / "final-public-artifact/public-tranche-reduction.json"
SOUTH_RESULT_SHA256 = "0919bd5ff66205b8183303a5aaf1688d323c153b0d928f0363d0a853d5f45370"
SEEDS = tuple(range(2026121301, 2026121341))
BOOTSTRAP_SEED = 2026121341
PRIOR_COUNT = 4800
REGION = "NGC_high"


@contextmanager
def module_path(*paths):
    original = sys.path[:]
    sys.path[:0] = map(str, paths)
    try:
        yield
    finally:
        sys.path[:] = original


with module_path(SOUTH):
    import reduce_tranche as south_reduce
    import run_tranche as south_run

read = south_run.read
sha256 = south_run.sha256
sync = south_run.sync


def include_north(data, seen, seed):
    # South's validator checks the common seed, shape, closure and lineage contract.
    if data["region"] != REGION:
        raise ValueError(f"Wrong North footprint for bank {seed}")
    south_run.include_bank({**data, "region": "SGC_high"}, seen, seed)


def north_validator():
    # Give the frozen reducer its own module globals so South retains its original contract.
    spec = importlib.util.spec_from_file_location("north_frozen_reducer", SOUTH / "reduce_tranche.py")
    reducer = importlib.util.module_from_spec(spec)
    with module_path(SOUTH):
        spec.loader.exec_module(reducer)
    reducer.SEEDS = SEEDS
    reducer.BOOTSTRAP_SEED = BOOTSTRAP_SEED
    reducer.include_bank = include_north
    return reducer


NORTH = north_validator()


def initial_lineage():
    seen = south_run.initial_lineage(ROOT / "immutable-replay", ROOT / "public-repeat-banks", ARCHIVE)
    if sha256(SOUTH_RESULT) != SOUTH_RESULT_SHA256:
        raise ValueError("Published South reduction digest mismatch")
    published = read(SOUTH_RESULT)
    folders = south_reduce.ordered_folders(SOUTH_BANKS)
    for folder, seed, expected in zip(folders, south_reduce.SEEDS, published["banks"], strict=True):
        if (expected["seed"] != seed
                or sha256(folder / "receipt.json") != expected["receipt_sha256"]
                or sha256(folder / "raw.json") != expected["raw_sha256"]):
            raise ValueError(f"South bank {seed} disagrees with the published digests")
        south_reduce.load_bank(folder, seed, seen, synthetic_fixture=False)
    if len(seen) != PRIOR_COUNT:
        raise ValueError("Incorrect starting North lineage")
    return seen


def paint_bank(fresh, bundle, catalog, manifest, seed, prior, output):
    painter = bundle / "painter"
    archive = bundle / "archive"
    original_run = fresh.painter.run
    original_seed = fresh.SEEDS["NGC"]
    fresh.SEEDS["NGC"] = seed
    try:
        fresh.execute(argparse.Namespace(
            cap="NGC", catalog=catalog, manifest=manifest, meshes=painter / "meshes.json",
            reference=painter / "radial", pilot=painter / "pilot-result.json",
            pilot_design=painter / "design-result.json", north=archive / "north-design.json",
            south=archive / "south-design.json", design=archive / "design.json",
            other=prior, output=output,
        ))
    finally:
        fresh.painter.run = original_run
        fresh.SEEDS["NGC"] = original_seed


def run_banks(output, seen, fresh, bundle, catalog, manifest, *, seeds=SEEDS, synthetic_fixture=False):
    committed = sorted(int(path.name) for path in output.iterdir() if path.name.isdecimal())
    if committed != list(seeds[:len(committed)]):
        raise ValueError("Completed directories must match the frozen contiguous North prefix")
    for seed in seeds:
        destination = output / str(seed)
        if destination.is_symlink():
            raise ValueError(f"Bank directory is a symlink for {seed}")
        if destination.exists():
            NORTH.load_bank(destination, seed, seen, synthetic_fixture=synthetic_fixture)
            print(json.dumps({"verified_existing_seed": seed}), flush=True)
            continue

        stage = Path(tempfile.mkdtemp(prefix=f"attempt-{seed}-", dir=output))
        raw = stage / "raw.json"
        prior = stage / "prior.json"
        prior.write_text(json.dumps({"fingerprints": [sorted(seen)]}))
        print(json.dumps({"starting_seed": seed}), flush=True)
        start = time.monotonic()
        paint_bank(fresh, bundle, catalog, manifest, seed, prior, raw)
        elapsed = time.monotonic() - start
        data = read(raw)
        receipt = {
            "seed": seed, "sha256": sha256(raw), "wall_seconds": elapsed,
            "paint_loop_seconds": sum(sum(axis) for axis in data["per_draw_seconds"]),
            "lineage_count": len(seen) + 80, "native_error": data["native_error"],
            "closure_error": data["closure_error"],
        }
        marker = stage / "receipt.json"
        with marker.open("x") as stream:
            json.dump(receipt, stream, indent=2, allow_nan=False)
        NORTH.load_bank(stage, seed, seen, synthetic_fixture=synthetic_fixture)
        sync(raw)
        sync(marker)
        sync(stage)
        stage.rename(destination)
        sync(output)
        print(json.dumps({"completed_bank": receipt}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=LANE / "banks")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.parent != LANE or output.name == "tests":
        parser.error("Output must be a dedicated direct child of the North tranche directory")
    output.mkdir(exist_ok=True)
    with (output / ".writer.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        seen = initial_lineage()
        painter = BUNDLE / "painter"
        with module_path(ARCHIVE, painter, painter / "radial", painter / "native"):
            import fresh
            run_banks(output, seen, fresh, BUNDLE, CATALOG, MANIFEST)


if __name__ == "__main__":
    main()
