"""Run the pinned public painter with a new seed and a frozen allocation."""
import argparse
import json
from pathlib import Path

import allocation as painter

painter.SEED = 2026120673
painter.COUNTS = (39, 32)
painter.ALLOCATIONS = {"balanced": (32, 32), "minimax": (39, 25)}

parser = argparse.ArgumentParser(description=__doc__)
for name in ("root", "manifest", "prior", "reference", "pilot", "design", "output"):
    parser.add_argument(name, type=Path)
args = parser.parse_args()
pilot = json.loads(args.pilot.read_text())
design = json.loads(args.design.read_text())
pilot["fingerprints"] += design["fingerprints"]
result = painter.run(args.root.resolve(), args.manifest, args.prior, args.reference, pilot)
args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
