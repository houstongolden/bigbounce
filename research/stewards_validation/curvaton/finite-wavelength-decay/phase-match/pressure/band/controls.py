"""Check late readout and remove averaged pressure with identical initial data."""
import json
from pathlib import Path

from measure import measure, np

HERE = Path(__file__).resolve().parent
data = json.loads((HERE/"results.json").read_text())
index = data["largest_residual_index"]
q = data["samples"][index]["q"]
late = measure(q,200,1e-9,end_ratio=.01)
dust = [measure(w,200,1e-8,pressure=False) for w in (data["band"][0],q,data["band"][1])]
E = np.array([row["envelope"] for row in dust])
log_q = np.log10([row["q"] for row in dust])
chord = np.interp(log_q[1],log_q[[0,2]],np.log10(E[[0,2]]))
print(json.dumps(dict(late_readout=late,late_ratio=.01,
                      dust_control=dust,dust_log10_ratio_to_chord=float(np.log10(E[1])-chord)),
                 indent=2,allow_nan=False))
