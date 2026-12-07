"""Run the pinned public painter with a new seed and a frozen allocation."""
import argparse
import inspect
import json
from pathlib import Path

import allocation as painter

# Rebind just the original painter's baseline region and historical draw lookup.
source = inspect.getsource(painter.run)
assert source.count('"SGC_high"') == 2
exec(compile(source.replace('"SGC_high"', '"NGC_high"'), '<pinned painter with the NGC baseline>', 'exec'), vars(painter))
painter.CAP = "NGC"
painter.SEED = 2026120677
painter.COUNTS = (39, 32)
painter.ALLOCATIONS = {"balanced": (32, 32), "minimax": (39, 25)}

parser = argparse.ArgumentParser(description=__doc__)
for name in ("root", "manifest", "prior", "reference", "pilot", "design", "south", "output"):
    parser.add_argument(name, type=Path)
args = parser.parse_args()
pilot = json.loads(args.pilot.read_text())
design = json.loads(args.design.read_text())
pilot["fingerprints"] += design["fingerprints"]
pilot["fingerprints"] += json.loads(args.south.read_text())["fingerprints"]
result = painter.run(args.root.resolve(), args.manifest, args.prior, args.reference, pilot)
args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
