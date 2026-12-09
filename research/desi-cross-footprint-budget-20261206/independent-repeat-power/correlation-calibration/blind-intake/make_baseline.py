"""Generate a cap baseline from verified inputs using two FFT estimators."""
import argparse
import importlib
import json
import math
from pathlib import Path
import sys

from intake import SCHEMA, encode, read_pinned, require
from eligibility import load_permit, permit_request
from paint_work import DEPENDENCY_DIRS, REQUIRED_INPUTS, bind_painter, bound_file
from verify_banks import GRID, REGIONS, finite

SIZE = 96
SIDE = "high"
CLOSURE_LIMIT = 1e-9
RELEASED_REPLAY_PINS = {
    "north": "309522bf2edf0ee30c39cb87e1d097af52e86d4640deaea0dedd8d8bebd8f61d",
    "south": "7a1eac1e9b8e3d1758b2dc4cbb79c8a9e2fea067a0004663ca51e5d54d71b334",
}


def bind_request(root, path, pinned):
    request = read_pinned(path, pinned)
    require(set(request) == {"schema", "family", "realization", "cap", "files"}
            and request["schema"] == SCHEMA and request["cap"] in REGIONS,
            "Invalid cap input request")
    require(isinstance(request["family"], str) and request["family"]
            and type(request["realization"]) is int and request["realization"] >= 0,
            "Invalid source realization")
    files = request["files"]
    require(set(files) == set(REQUIRED_INPUTS), "Incomplete input file roles")
    paths = {role: bound_file(root, files[role]) for role in REQUIRED_INPUTS}
    require(len(set(paths.values())) == len(paths), "A source file is reused in two roles")
    return request, paths


def check_baseline(native, manual, modes, k, alpha):
    """Accept the unperturbed cross only if native and manual FFTs agree."""
    require(list(modes) == native["mode_counts"] and list(k) == GRID
            and len(native["k"]) == len(GRID)
            and all(finite(b) and math.isclose(a, b, rel_tol=1e-13)
                    for a, b in zip(GRID, native["k"], strict=True)),
            "Native and manual FFT geometry differs")
    require(len(alpha) == 2 and all(finite(a) and a > 0 for a in alpha), "Invalid FKP alphas")
    raw = native["raw_real"][0]
    require(len(raw) == len(manual) == len(GRID) and all(map(finite, raw)) and all(map(finite, manual)),
            "Invalid raw monopole")
    require(finite(native["normalization"]) and native["normalization"] > 0, "Invalid native normalization")
    scale = max(map(abs, manual))
    native_peak = max(map(abs, raw))
    require(scale > 0 and native_peak > 0, "Degenerate baseline")
    error = max(abs(a - b) for a, b in zip(raw, manual, strict=True)) / native_peak
    require(error < CLOSURE_LIMIT, "Independent FFT baseline closure failed")
    return {
        "k": list(k), "mode_counts": list(modes), "alpha": list(alpha), "baseline_raw": list(manual),
        "baseline_peak": scale, "native_normalization": native["normalization"],
        "native_baseline_peak_normalized_error": error,
    }


def measure(mesh, paths):
    require(mesh.MPI.COMM_WORLD.size == 1, "Expected one MPI rank")
    data = [mesh.read_selection(paths[f"{tracer}_tracer"])[SIDE] for tracer in mesh.TRACERS]
    randoms = [mesh.read_randoms(paths[f"{tracer}_random"])[SIDE] for tracer in mesh.TRACERS]
    native = mesh.reference_for_size(data, randoms, SIZE)
    compensation, shell, modes, k = mesh.monopole_geometry(SIZE)
    data_modes, random_modes, alpha = mesh.baseline_fields(data, randoms, SIZE)
    qso, lrg = [observed - random for observed, random in zip(data_modes, random_modes, strict=True)]
    manual = shell(qso * lrg.conj() * compensation)
    return check_baseline(native, manual.tolist(), modes.tolist(), k.tolist(), [float(value) for value in alpha])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "request", "bundle", "bundle-manifest", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    for name in ("request", "bundle"):
        parser.add_argument(f"--{name}-sha256", required=True)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--eligibility", type=Path)
    modes.add_argument("--released-reference-replay", action="store_true")
    parser.add_argument("--custody-key", type=Path)
    args = parser.parse_args()
    try:
        require(not args.output.exists() and not args.output.is_symlink(), "Baseline output already exists")
        requested = read_pinned(args.request, args.request_sha256)
        if args.released_reference_replay:
            require(RELEASED_REPLAY_PINS.get(requested["cap"]) == args.request_sha256,
                    "Released replay is limited to the pre-pinned EZmock 1 requests")
        else:
            require(args.custody_key is not None, "Missing private custody key")
            permit_request(load_permit(args.eligibility, args.custody_key.read_bytes()), requested, args.request_sha256)
        request, paths = bind_request(args.inputs.resolve(), args.request, args.request_sha256)
        bundle = args.bundle.resolve()
        bind_painter(bundle, args.bundle_manifest, args.bundle_sha256)
        sys.path[:0] = [str(bundle / name) for name in DEPENDENCY_DIRS]
        mesh = importlib.import_module("mesh_replay")
        require(Path(mesh.__file__).resolve() == bundle / "radial" / "mesh_replay.py",
                "Unexpected loaded mesh module")
        baseline = measure(mesh, paths)
        baseline["spectra_inputs_sha256"] = {
            role: row["sha256"] for role, row in request["files"].items() if not role.endswith("_density")
        }
        baseline["baseline_input_request_sha256"] = args.request_sha256
        baseline["baseline_painter_bundle_sha256"] = args.bundle_sha256
        payload = encode({**request, "baseline": baseline}) + b"\n"
        with args.output.open("xb") as output:
            output.write(payload)
        print(json.dumps({"scope": "Generated one unperturbed baseline", "shells": len(GRID),
                          "native_baseline_peak_normalized_error": baseline["native_baseline_peak_normalized_error"]}))
    except (ValueError, KeyError, TypeError, OSError, ArithmeticError, AssertionError, ImportError) as err:
        parser.exit(2, f"Baseline rejected in private runtime ({type(err).__name__}): {err}\n")


if __name__ == "__main__":
    main()
