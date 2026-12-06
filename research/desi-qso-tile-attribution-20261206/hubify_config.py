"""Describe an evidence-only Hubify replay of the DESI tile result."""
import json
from pathlib import Path
import sys

source, output, parent, python = sys.argv[1:]
prefix = "research/desi-qso-tile-attribution-20261206"
root = "{source}/" + prefix
parent_path = "research/desi-tracer-attribution-20261206/result.json"
assert parent == parent_path
config = {
    "hubify_repro": "0.1", "lab": "bigbounce", "source": str(Path(source).resolve()),
    "manifest": "level0.manifest.json",
    "level0": {"hash_globs": [prefix + "/*", parent_path], "stat_dirs": []},
    "level2": {"remote": {"public_map": []}},
    "level3": {
        "name": "desi-qso-tile-attribution-v1", "component": "BigBounce DESI",
        "command": [python, root + "/verify.py", root + "/result.json", "{source}/" + parent_path,
                    root + "/summary.json", "{lab_root}/result.json"],
        "cwd": "{lab_root}", "result_json": "result.json", "budget_seconds": 30,
        "expect_exit_code": 0, "scope": "Replay saved tile-group projections and the parent draw archive.",
    },
}
Path(output).write_text(json.dumps(config, indent=2) + "\n")
