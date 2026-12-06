"""Generate the author insert table from the archived velocity-damping batches."""
from hashlib import sha256
import json
from pathlib import Path

source = Path("../velocity-damping.json").read_bytes()
assert sha256(source).hexdigest() == "31ff0d5339d8127be4f57dfe85d4e278c9e4c59d6676092eb811644b160796f0"
record = json.loads(source)
assert record["sigmas_QSO_LRG_Mpc_per_h"][-1] == [10,10]
assert record["input_k_max"] == [.02,.08]
assert record["quantities"][3] == "change in total convolved power"
estimates = record["simultaneous"]["means"][-1]
intervals = record["simultaneous"]["joint_95_intervals"][-1]
rows = []
for i,k in enumerate(record["output_centroids"]):
    fields = [f"{k:.6f}"]
    for band in range(2):
        m=estimates[band][3][i]
        low,high=intervals[band][3][i]
        fields.append("$" + f"{m:+.4f}" + "$" + f" [{low:+.4f}, {high:+.4f}]")
    rows.append(" & ".join(fields) + r" \\")
Path("table-rows.tex").write_text("\n".join([*rows,r"\bottomrule"])+"\n")
