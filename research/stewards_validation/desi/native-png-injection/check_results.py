"""Recompute the native and fixed-normalization diagnostics from retained powers."""
import json
from pathlib import Path

import numpy as np

record = json.loads(Path(__file__).with_name("results.json").read_text())
template = np.asarray(record["template_per_unit"])[0]
amplitudes = []
for case in record["cases"]:
    p = np.asarray(case["power_native"])
    norms = np.asarray(case["norms"])
    assert p.shape == (5,2,9) and np.isfinite(p).all() and (norms>0).all()
    fixed = p*(norms/norms[0])[:,None,None]
    slopes = []
    for field,pair,name in ((fixed,(1,2),"fixed_odd"),(fixed,(3,4),"control_odd")):
        odd = (field[pair[0]]-field[pair[1]])/2
        np.testing.assert_allclose(case[name],odd)
        slopes.append(np.linalg.lstsq(template[:,None],odd[0],rcond=None)[0][0])
    raw = (p[1,0]-p[2,0])/2
    slopes.append(np.linalg.lstsq(template[:,None],raw,rcond=None)[0][0])
    amplitudes.append(slopes)
keys = ("odd_amplitude","control_amplitude","native_odd_amplitude")
for name, values in zip(keys,np.array(amplitudes).T):
    result = record["aggregate"][name]
    np.testing.assert_allclose([result["mean"],result["mc_se"]],
                               [values.mean(),values.std(ddof=1)/np.sqrt(len(values))])
assert len(set(c["seed"] for c in record["cases"])) == 8
print("Verified 40 spectra and three amplitude projections from their bandpowers.")
