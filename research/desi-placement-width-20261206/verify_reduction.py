"""Verify the replayable report against the paired records and frozen broad arm."""
import json
from pathlib import Path
import sys

import permutation_check
from summarize import summarize

paired, prior, expected, output = map(Path, sys.argv[1:])
observed = summarize(json.loads(paired.read_text()), json.loads(prior.read_text()))
if observed != json.loads(expected.read_text()):
    raise SystemExit("Archived width summary differs from paired-record reduction.")
permutation_check.check()
output.write_text(json.dumps({
    "regions": len(observed), "draws_per_region": 8,
    "validated_paired_cells": len(observed)*8*9*2,
    "scope": "Independent exact permutation enumeration and archived paired-record reduction",
}, indent=2) + "\n")
