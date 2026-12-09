"""Bind one allocated DESI job to the verified inputs and paint locally."""
import argparse
import fcntl
import hashlib
import hmac
import importlib
import json
import math
from pathlib import Path
import sys
import tempfile
import time

from intake import MAX_SEED, SCHEMA, digest, encode, read_pinned, require
from verify_banks import ALLOCATIONS, GRID, REGIONS, finite, read_json, read_private, verify_raw

REQUIRED_INPUTS = ("QSO_tracer", "QSO_random", "LRG_tracer", "LRG_random", "QSO_density", "LRG_density")
DEPENDENCY_DIRS = ("painter", "radial", "native", "fit-dev")


def bound_file(root, entry):
    require(digest(entry["sha256"]) and isinstance(entry["path"], str), "Invalid file metadata")
    relative = Path(entry["path"])
    require(not relative.is_absolute() and ".." not in relative.parts, "Invalid relative file path")
    name = root / relative
    require(name.resolve() == name and name.is_file(), "Missing or redirected bound file")
    with name.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    require(hmac.compare_digest(actual, entry["sha256"]), "Bound file hash mismatch")
    return name


def resolve_job(worklist, receipt, key, seed):
    require(len(key) == 32 and worklist["schema"] == receipt["schema"] == SCHEMA, "Invalid worklist scope")
    commit = hmac.digest(key, encode([SCHEMA, "private-worklist", worklist]), "sha256").hex()
    require(hmac.compare_digest(receipt["commitment"], commit), "Worklist commitment mismatch")
    matches = [job for job in worklist["work_items"] if job["seed"] == seed]
    require(len(matches) == 1 and type(seed) is int and 0 <= seed <= MAX_SEED, "Invalid assigned seed")
    return matches[0]


def bind_inputs(job, family, root, manifest_path):
    manifest = read_pinned(manifest_path, job["input_manifest_sha256"])
    require(manifest["schema"] == SCHEMA and manifest["family"] == family
            and manifest["realization"] == job["realization"] and manifest["cap"] == job["cap"],
            "Input manifest does not match allocated job")
    files = manifest["files"]
    require(set(files) == set(REQUIRED_INPUTS), "Incomplete input file roles")
    sources = {role: files[role]["sha256"] for role in REQUIRED_INPUTS[:4]}
    require(files["LRG_tracer"]["sha256"] == job["catalog_sha256"], "Primary cap catalogue mismatch")
    bound = {role: bound_file(root, files[role]) for role in REQUIRED_INPUTS}
    require(len(set(bound.values())) == len(bound), "A source file is reused in two roles")
    baseline = manifest["baseline"]
    require(baseline["spectra_inputs_sha256"] == sources and baseline["k"] == GRID,
            "Baseline input lineage or shell grid differs from approved inputs")
    require(len(baseline["mode_counts"]) == len(GRID)
            and all(type(value) is int and value > 0 for value in baseline["mode_counts"]), "Invalid baseline mode counts")
    require(len(baseline["alpha"]) == 2 and all(finite(value) and value > 0 for value in baseline["alpha"]),
            "Invalid baseline normalization")
    require(len(baseline["baseline_raw"]) == len(GRID) and all(map(finite, baseline["baseline_raw"]))
            and finite(baseline["baseline_peak"]) and baseline["baseline_peak"] > 0
            and math.isclose(baseline["baseline_peak"], max(map(abs, baseline["baseline_raw"])), rel_tol=1e-12),
            "Invalid baseline amplitude")
    paths = [{role: bound[f"{tracer}_{role}"] for role in ("tracer", "random")} for tracer in ("QSO", "LRG")]
    models = [bound["QSO_density"], bound["LRG_density"]]
    require(len({path.name for path in models}) == len(models), "Ambiguous density role names")
    density = {bound[role].name: files[role]["sha256"] for role in REQUIRED_INPUTS[4:]}
    return paths, models, baseline, density


def bind_painter(root, manifest_path, expected):
    bundle = read_pinned(manifest_path, expected)
    python = Path(sys.executable).resolve()
    with python.open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == bundle["python_sha256"],
                "Python executable hash mismatch")
    entries = bundle["files"]
    matched = {entry["path"]: bound_file(root, entry) for entry in entries}
    # The approved bundle isolates the modules eligible for local imports.
    local_sources = {
        str(file.relative_to(root)) for folder in DEPENDENCY_DIRS for file in (root / folder).glob("*.py")
    }
    require(local_sources <= matched.keys() and "painter/allocation.py" in matched,
            "Bundle does not bind all eligible local Python source")
    return matched["painter/allocation.py"]


def paint(args, worklist, receipt, key):
    job = resolve_job(worklist, receipt, key, args.seed)
    require(args.archive.is_dir() and not args.archive.is_symlink(), "Expected private archive directory")
    target = args.archive / str(args.seed)
    with (args.archive / ".writer.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(not target.exists() and not target.is_symlink(), "Completed bank already exists")
        paths, models, baseline, density = bind_inputs(job, worklist["family"], args.inputs.resolve(), args.manifest)
        bundle_root = args.bundle.resolve()
        allocation_file = bind_painter(bundle_root, args.bundle_manifest, args.bundle_sha256)
        fingerprints = read_pinned(args.prior, args.prior_sha256)["fingerprints"]
        require(isinstance(fingerprints, list) and fingerprints and all(map(digest, fingerprints))
                and len(set(fingerprints)) == len(fingerprints), "Invalid prior draw ledger")
        sys.path[:0] = [str(bundle_root / name) for name in DEPENDENCY_DIRS]
        allocation = importlib.import_module("allocation")
        require(Path(allocation.__file__).resolve() == allocation_file, "Unexpected loaded painter module")
        start = time.monotonic()
        raw = encode(allocation.run_bound(
            paths, models, baseline, {"fingerprints": [fingerprints]},
            cap=REGIONS[job["cap"]].split("_")[0], seed=args.seed,
            counts=(48, 32), allocations=ALLOCATIONS,
        ))
        raw_sha = hashlib.sha256(raw).hexdigest()
        _, actual_density = verify_raw(raw, raw_sha, args.seed, job["cap"], set(fingerprints))
        require(density == actual_density, "Painter reported different density inputs")
        result = {**job, "painter_bundle_sha256": args.bundle_sha256, "raw_sha256": raw_sha,
                  "input_density_sha256": density, "wall_seconds": time.monotonic() - start,
                  "historical_fingerprints_sha256": args.prior_sha256}
        # A failed attempt leaves no completed seed directory.
        stage = Path(tempfile.mkdtemp(prefix=f"attempt-{args.seed}-", dir=args.archive))
        (stage / "raw.json").write_bytes(raw)
        (stage / "completion.json").write_bytes(encode(result) + b"\n")
        stage.rename(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("worklist", "receipt", "custody-key", "inputs", "manifest", "bundle", "bundle-manifest",
                 "prior", "archive"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--bundle-sha256", required=True)
    parser.add_argument("--prior-sha256", required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--preflight-only", action="store_true")
    args = parser.parse_args()
    try:
        worklist = read_json(read_private(args.worklist))
        receipt = read_json(read_private(args.receipt))
        key = read_private(args.custody_key)
        if args.preflight_only:
            job = resolve_job(worklist, receipt, key, args.seed)
            bind_inputs(job, worklist["family"], args.inputs.resolve(), args.manifest)
            bind_painter(args.bundle.resolve(), args.bundle_manifest, args.bundle_sha256)
            print(json.dumps({"scope": "Verified files and executable before painting", "bound_input_roles": 6}))
        else:
            paint(args, worklist, receipt, key)
            print(json.dumps({"scope": "Committed one private bank", "completed": 1}))
    except (ValueError, KeyError, TypeError, OSError, ArithmeticError, AssertionError, ImportError):
        parser.exit(2, "Painter rejected: inspect the private worklist, inputs and pinned runtime\n")


if __name__ == "__main__":
    main()
