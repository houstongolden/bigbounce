"""Rehearse one frozen trial footprint and report its prespecified gates."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

import fresh
from reduction import ratios_for_allocations

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "archive"
PAINTER = ROOT / "painter"
ALLOCATION = (48, 24)


def load(path):
    return json.loads(path.read_text())


def write_new(path, data):
    with path.open("x") as out:
        print(json.dumps(data, indent=2, allow_nan=False), file=out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial", type=int, choices=range(1, 60))
    parser.add_argument("cap", choices=("NGC", "SGC"))
    parser.add_argument("catalog", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()

    design = load(ARCHIVE / "design.json")
    if tuple(design["winner"]["allocation"]) != ALLOCATION:
        raise ValueError("Frozen design allocation has changed")

    index = args.trial
    cap = args.cap
    folder = ROOT / f"trial-{index:02d}"
    if cap == "NGC":
        if index > 1:
            prior = ROOT / f"trial-{index-1:02d}"
            if not all(load(prior / f"{region}-gates.json")["all_pass"] for region in ("NGC", "SGC")):
                raise ValueError("An earlier trial failed")
        folder.mkdir()
    elif not load(folder / "NGC-gates.json")["all_pass"]:
        raise ValueError("The northern failure already fixes the trial decision")

    earlier = [ARCHIVE / f"result-{region}.json" for region in ("NGC", "SGC")]
    earlier.extend(path for path in sorted(ROOT.glob("trial-*/raw-*.json")) if path.parent != folder)
    if cap == "SGC":
        earlier.append(folder / "raw-NGC.json")
    historical = [axis for path in earlier for axis in load(path)["fingerprints"]]
    prior_file = folder / f"{cap}-prior-fingerprints.json"
    write_new(prior_file, {"fingerprints": historical})

    index_offset = 0 if cap == "SGC" else -1
    seed = 2026120900 + 2 * index + index_offset
    fresh.SEEDS[cap] = seed
    raw_path = folder / f"raw-{cap}.json"
    if raw_path.exists():
        raise FileExistsError(raw_path)
    fresh.execute(argparse.Namespace(
        cap=cap, catalog=args.catalog, manifest=args.manifest,
        meshes=PAINTER / "meshes.json", reference=PAINTER / "radial",
        pilot=PAINTER / "pilot-result.json", pilot_design=PAINTER / "design-result.json",
        north=ARCHIVE / "north-design.json", south=ARCHIVE / "south-design.json",
        design=ARCHIVE / "design.json", other=prior_file, output=raw_path,
    ))

    data = load(raw_path)
    bank = np.asarray(data["counts_minus_fkp_points"])
    if data["seed"] != seed or data["region"] != cap + "_high" or bank.shape != (48, 32, 9):
        raise ValueError("Unexpected regional draw bank")
    if not np.isfinite(bank).all() or not (data["native_error"] < 1e-9 and data["closure_error"] < 1e-9):
        raise ValueError("Failed finite or closure validation")
    fingerprints = {value for axis in data["fingerprints"] for value in axis}
    if len(fingerprints) != 80 or fingerprints & {value for axis in historical for value in axis}:
        raise ValueError("Unexpected fingerprint count or overlap")
    estimates = ratios_for_allocations(bank, ALLOCATION)
    ratio = np.array(estimates["matched_budget"]["se"]) / estimates["balanced"]["se"]
    q, lrg = data["per_draw_seconds"]
    times = (sum(q[:32]) + sum(lrg[:32]), sum(q) + sum(lrg[:24]))
    if not all(np.isfinite(times)) or min(times) <= 0:
        raise ValueError("Invalid painting times")
    gates = {
        "first_shell": bool(ratio[0] <= .95),
        "all_shells": bool(ratio.max() <= 1.05),
        "paint_budget": times[1] <= times[0],
    }
    outcome = {
        "trial": index, "footprint": cap, "seed": seed, "first_shell_se_ratio": float(ratio[0]),
        "greatest_se_ratio": float(ratio.max()), "all_se_ratios": ratio.tolist(),
        "paint_seconds_balanced": times[0], "paint_seconds_challenger": times[1], "gates": gates,
        "all_pass": all(gates.values()), "raw_sha256": sha256(raw_path.read_bytes()).hexdigest(),
        "disjoint_draws": len(fingerprints), "native_error": data["native_error"],
        "closure_error": data["closure_error"],
    }
    write_new(folder / f"{cap}-gates.json", outcome)
    print(json.dumps(outcome), flush=True)


if __name__ == "__main__":
    main()
