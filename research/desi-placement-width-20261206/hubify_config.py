"""Write a local Hubify reproduce-verify configuration."""
import json
from pathlib import Path
import sys

archive = "research/desi-placement-width-20261206"
prior = "research/desi-placement-mesh-20261206/meshes.json"
source = Path(sys.argv[1]).resolve()
config = {
    "hubify_repro": "0.1", "lab": "bigbounce", "source": str(source),
    "manifest": "level0.manifest.json",
    "level0": {"hash_globs": [archive + "/*", prior], "stat_dirs": []},
    "level2": {"remote": {"public_map": []}},
    "level3": {
        "name": "desi-placement-width-v1", "component": "BigBounce DESI",
        "command": [sys.executable, f"{{source}}/{archive}/verify_reduction.py",
                    f"{{source}}/{archive}/shifts.json", f"{{source}}/{prior}",
                    f"{{source}}/{archive}/summary.json", "{lab_root}/result.json"],
        "cwd": "{lab_root}", "result_json": "result.json", "budget_seconds": 30,
        "expect_exit_code": 0, "scope": "Replays archived pairs and exact enumeration using standard Python."
    },
}
Path(sys.argv[2]).write_text(json.dumps(config, indent=2) + "\n")
