"""Measure the interior acoustic transfer on the frozen conditional decay history."""
import json
from pathlib import Path
import sys

import numpy as np

PARENT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PARENT))
from envelope import measure


def main():
    q = np.geomspace(.0003,.03,17)
    samples = [measure(float(w),200,1e-8) for w in q]
    amplitude = np.array([record["envelope"] for record in samples])
    chord = np.interp(np.log10(q),np.log10(q[[0,-1]]),np.log10(amplitude[[0,-1]]))
    offsets = np.log10(amplitude)-chord
    index = int(np.argmax(np.abs(offsets[1:-1])))+1
    prior = json.loads((PARENT/"envelope.json").read_text())
    reference = [row["envelope"] for row in prior if row["turn"]==200 and row["tol"]==1e-8]
    np.testing.assert_allclose(amplitude[[0,-1]],reference,atol=1e-10,rtol=1e-7)
    for sample, residual in zip(samples, offsets, strict=True):
        sample["log10_ratio_to_chord"] = float(residual)
        sample["instantaneous_fraction"] = sample["terminal_abs_X"]/sample["envelope"]
    changes = np.diff(amplitude)
    extrema = [dict(index=i,q=float(q[i]),kind="minimum" if changes[i-1]<0 else "maximum")
               for i in range(1,len(q)-1) if changes[i-1]*changes[i]<0]
    controls = [measure(float(q[index]),turn,tol) for turn,tol in ((100,1e-8),(200,1e-9))]
    return dict(band=q[[0,-1]].tolist(),largest_residual_index=index,samples=samples,
                sampled_extrema=extrema,controls=controls)


if __name__=="__main__":
    print(json.dumps(main(),indent=2,allow_nan=False))
