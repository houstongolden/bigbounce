"""Configure the project's normal Hubify artifact verification entry point."""
import json
from pathlib import Path
import sys

source = Path(sys.argv[1]).resolve()
prefix = "research/desi-angular-radial-20261206"
script = "{source}/" + prefix
config = {"hubify_repro": "0.1", "lab": "bigbounce", "source": str(source),
          "manifest": "level0.manifest.json",
          "level0": {"hash_globs": [prefix + "/*"], "stat_dirs": []},
          "level2": {"remote": {"public_map": []}},
          "level3": {"name": "desi-angular-radial-v1", "component": "BigBounce DESI",
                     "command": [sys.executable, script + "/reduce.py", script + "/result.json",
                                 script + "/summary.json", "--verification", "{lab_root}/result.json"],
                     "cwd": "{lab_root}", "result_json": "result.json", "budget_seconds": 30,
                     "expect_exit_code": 0, "scope": "Re-reduce spectra and verify the matched marginals."}}
Path(sys.argv[2]).write_text(json.dumps(config, indent=2) + "\n")
