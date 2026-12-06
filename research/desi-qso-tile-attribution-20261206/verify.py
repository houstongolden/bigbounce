"""Verify the immutable summary against raw tile and parent cross-power draws."""
import argparse
import hashlib
import json
from pathlib import Path

from reduce import reduce


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("result", "parent", "summary", "receipt"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = json.loads(args.result.read_text())
    parent = args.parent.read_bytes()
    assert result["parent_sha256"] == hashlib.sha256(parent).hexdigest(), "parent digest mismatch"
    regenerated = reduce(result, json.loads(parent))
    expected = json.loads(args.summary.read_text())
    assert regenerated == expected, "summary disagrees with raw and archived projections"
    checks = [entry for region in result["regions"].values()
              for draw in region["draws"] for entry in draw["responses"]]
    receipt = {
        "passed": True,
        "target_region_draw_checks": len(checks),
        "shell_archive_checks": len(checks) * 9,
        "max_field_error": max(entry["field_error"] for entry in checks),
        "max_shell_error": max(entry["shell_error"] for entry in checks),
    }
    args.receipt.write_text(json.dumps(receipt, indent=2) + "\n")
