"""Re-reduce the public packet and bind the observational selection bytes."""
import hashlib
import json
from pathlib import Path
import sys

from summarize import reduce

measurements, summary, result = map(Path, sys.argv[1:])
paired = json.loads(measurements.read_text())
assert paired["seed"] == 2026120615
for name, sha in paired["dr1_observational_inputs"].items():
    source = measurements.parent / "dr1-v1.5" / name
    assert hashlib.sha256(source.read_bytes()).hexdigest() == sha
observed = reduce(paired)
if observed != json.loads(summary.read_text()):
    raise SystemExit("Archived summary differs from the raw paired reduction.")
result.write_text(json.dumps({"sourceCurvesVerified":len(paired["dr1_observational_inputs"]),
    "regions":len(observed["regions"]),"pairedShells":4*8*9*2,
    "scope":"Checks pinned selection files and recomputes the recorded paired shell statistics"},
    indent=2)+"\n")
