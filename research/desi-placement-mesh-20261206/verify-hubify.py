"""Generate a local Hubify verification configuration for the committed packet."""
import argparse
import json
from pathlib import Path
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("directory", type=Path)
parser.add_argument("source", type=Path)
args = parser.parse_args()
root = args.directory.resolve()
root.mkdir(parents=True, exist_ok=True)
archive = "research/desi-placement-mesh-20261206"
config = {
    "hubify_repro": "0.1",
    "lab": "bigbounce",
    "source": str(args.source.resolve()),
    "manifest": "level0.manifest.json",
    "level0": {"hash_globs": [archive + "/*"], "stat_dirs": []},
    "level2": {"remote": {"public_map": []}},
    "level3": {
        "name": "desi-placement-paired-mesh-v1",
        "component": "BigBounce DESI",
        "command": [sys.executable, "{source}/" + archive + "/verify_reduction.py",
                    "{source}/" + archive + "/meshes.json",
                    "{source}/" + archive + "/summary.json", "{lab_root}/result.json"],
        "cwd": "{lab_root}",
        "result_json": "result.json",
        "budget_seconds": 30,
        "expect_exit_code": 0,
        "scope": "Checks archived paired math and physical mode identities. Does not re-read catalogues.",
    },
}
(root / "reproduce-verify.json").write_text(json.dumps(config, indent=2) + "\n")
