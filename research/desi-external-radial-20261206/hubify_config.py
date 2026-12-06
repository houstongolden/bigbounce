"""Generate the local Hubify verification configuration for this packet."""
from pathlib import Path
import json
import sys

prefix = "research/desi-external-radial-20261206"
source = Path(sys.argv[1]).resolve()
config={"hubify_repro":"0.1","lab":"bigbounce","source":str(source),
    "manifest":"level0.manifest.json",
    "level0":{"hash_globs":[prefix+"/*",prefix+"/dr1-v1.5/*"],"stat_dirs":[]},
    "level2":{"remote":{"public_map":[]}},
    "level3":{"name":"desi-external-radial-v1","component":"BigBounce DESI",
      "command":[sys.executable,"{source}/"+prefix+"/verify_reduction.py","{source}/"+prefix+"/result.json",
                 "{source}/"+prefix+"/summary.json","{lab_root}/result.json"],
      "cwd":"{lab_root}","result_json":"result.json","budget_seconds":30,"expect_exit_code":0,
      "scope":"Checks four pinned DR1 curves and re-reduces archived paired measurements."}}
Path(sys.argv[2]).write_text(json.dumps(config,indent=2)+"\n")
