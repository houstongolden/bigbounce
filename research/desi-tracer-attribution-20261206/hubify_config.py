"""Configure the standard Hubify verifier for the mixed-tracer packet."""
import json
from pathlib import Path
import sys

prefix = "research/desi-tracer-attribution-20261206"
source = Path(sys.argv[1]).resolve()
path = "{source}/" + prefix
config = {"hubify_repro":"0.1","lab":"bigbounce","source":str(source),
          "manifest":"level0.manifest.json","level0":{"hash_globs":[prefix+"/*"],"stat_dirs":[]},
          "level2":{"remote":{"public_map":[]}},
          "level3":{"name":"desi-tracer-attribution-v1","component":"BigBounce DESI",
                    "command":[sys.executable,path+"/reduce.py",path+"/result.json",
                               path+"/previous-summary.json",path+"/summary.json",
                               "--verification","{lab_root}/result.json"],
                    "cwd":"{lab_root}","result_json":"result.json","budget_seconds":30,
                    "expect_exit_code":0,"scope":"Check tracer contrasts and independent Fourier closure."}}
Path(sys.argv[2]).write_text(json.dumps(config,indent=2)+"\n")
