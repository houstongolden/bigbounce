"""Re-reduce archived paired outputs and verify the displayed summary."""
import json
from pathlib import Path
import sys

from reduce import summarize


def verify(raw: Path, expected: Path, result: Path):
    original = json.loads(expected.read_text())
    computed = summarize(json.loads(raw.read_text()))
    if computed != original:
        raise SystemExit("Archived mesh summary differs from the paired-draw reduction")
    output = {
        "accepted": True,
        "comparisons": computed["aggregate"],
        "scope": "Archived paired statistics, Fourier lattice and permutation identity",
    }
    result.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    verify(*(Path(arg) for arg in sys.argv[1:]))
