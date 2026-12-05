"""Reconstruct the mass-ramp map with midpoint matrix exponentials."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import expm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
from inherited_mode import A0, H0, MU, onset


def midpoint_map(q, cells):
    dt = 1 / cells
    transfer = np.eye(2)
    k2 = (q / (A0 * H0)) ** 2
    for t in (np.arange(cells) + .5) * dt:
        expansion = 1 + 2 * t
        mass2 = MU**2 * t**3 * (10 + t * (-15 + 6*t))
        generator = np.array([[0, 1], [-mass2 - k2/expansion, -3/expansion]])
        transfer = expm(dt * generator) @ transfer
    transfer[1] /= MU
    return transfer


def main():
    receipt = json.loads((HERE / "decompose.json").read_text())
    expected_det = 3**(-1.5)/MU
    rows = []
    for q in receipt["q"]:
        low, high = (midpoint_map(q, n) for n in (512, 1024))
        extrapolated = high + (high - low)/3
        reference = np.column_stack([onset(q, x.astype(complex)).real for x in np.eye(2)])
        rel_error = np.linalg.norm(extrapolated-reference)/np.linalg.norm(reference)
        det_ratio = np.linalg.det(extrapolated)/expected_det
        assert rel_error < 2e-8
        assert abs(det_ratio - 1) < 2e-8
        rows.append(dict(q=q, relative_map_error=float(rel_error),
                         determinant_ratio=float(det_ratio), map=extrapolated.tolist()))
    print(json.dumps(rows, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
