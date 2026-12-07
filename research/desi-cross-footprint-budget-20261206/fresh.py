"""Paint the frozen allocation using new seeds in the public development mock."""

import argparse
from hashlib import sha256
import inspect
import json
from pathlib import Path

import allocation as painter

SEEDS = {"NGC": 2026120781, "SGC": 2026120782}


def read(path):
    return json.loads(path.read_text())


def execute(args):
    design = read(args.design)
    for cap, name in (("NGC", "north"), ("SGC", "south")):
        path = getattr(args, name)
        if sha256(path.read_bytes()).hexdigest() != design["source_sha256"][f"{cap}_high"]:
            raise ValueError("Design input disagrees with the frozen selection")
    chosen = tuple(design["winner"]["allocation"])
    if chosen == (32, 32):
        raise ValueError("The frozen search selected the balanced reference")

    cap = args.cap
    if cap != "SGC":
        source = inspect.getsource(painter.run)
        if source.count('"SGC_high"') != 2:
            raise ValueError("The pinned painter's baseline mapping changed")
        exec(compile(source.replace('"SGC_high"', f'"{cap}_high"'),
                     "<pinned painter with north baseline>", "exec"), vars(painter))
    painter.CAP = cap
    painter.SEED = SEEDS[cap]
    painter.COUNTS = tuple(max(32, a) for a in chosen)
    painter.ALLOCATIONS = {"balanced": (32, 32), "matched_budget": chosen}
    historical = read(args.pilot)
    for doc in (args.pilot_design, args.north, args.south):
        historical["fingerprints"] += read(doc)["fingerprints"]
    if args.other:
        historical["fingerprints"] += read(args.other)["fingerprints"]
    output = painter.run(args.catalog.resolve(), args.manifest, args.meshes, args.reference, historical)
    args.output.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cap", choices=tuple(SEEDS))
    for field in ("catalog", "manifest", "meshes", "reference", "pilot", "pilot_design",
                  "north", "south", "design", "output"):
        cli.add_argument(field, type=Path)
    cli.add_argument("--other", type=Path)
    execute(cli.parse_args())
