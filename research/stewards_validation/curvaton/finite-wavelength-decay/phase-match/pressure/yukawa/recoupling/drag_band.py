"""Check the acoustic shape under a second momentum-transfer prescription."""
import json

import numpy as np

from perturbations import HERE, envelope


def main():
    baseline = json.loads((HERE/"modes.json").read_text())
    rows = baseline["rows"]
    qs = [row["q"] for row in rows]
    endpoints = [envelope(q,200,1e-9,drag=1.) for q in (qs[0],qs[-1])]
    changed = [endpoints[0],baseline["extra_drag"],endpoints[1]]
    assert all(row["max_constraint"] < 2e-6 for row in changed)
    normalized = np.array([row["envelope"] for row in changed])/abs(baseline["large_scale_zeta"])
    logq,logs = np.log10(qs),np.log10(normalized)
    chord = logs[1]-np.interp(logq[1],logq[[0,-1]],logs[[0,-1]])
    print(json.dumps(dict(rows=changed,acoustic_per_large_scale_zeta=normalized.tolist(),
                          ratios_to_donor_frame=(normalized/baseline["normalized"]).tolist(),
                          chord_deviation_dex=float(chord)),indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
