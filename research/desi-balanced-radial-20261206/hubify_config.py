"""Build the standard Hubify verifier configuration for the balanced packet."""
import json
from pathlib import Path
import sys

prefix = "research/desi-balanced-radial-20261206"
source = Path(sys.argv[1]).resolve()
script = "{source}/" + prefix
config = {"hubify_repro":"0.1", "lab":"bigbounce", "source":str(source),
          "manifest":"level0.manifest.json", "level0":{"hash_globs":[prefix+"/*"],"stat_dirs":[]},
          "level2":{"remote":{"public_map":[]}},
          "level3":{"name":"desi-balanced-radial-v1","component":"BigBounce DESI",
                    "command":[sys.executable, script+"/verify_balance.py",script+"/result.json",
                               script+"/previous-summary.json",script+"/summary.json",
                               "--verification","{lab_root}/result.json"],
                    "cwd":"{lab_root}","result_json":"result.json","budget_seconds":30,
                    "expect_exit_code":0,"scope":"Verify cap redshift balance and re-reduce the interaction."}}
Path(sys.argv[2]).write_text(json.dumps(config,indent=2)+"\n")
