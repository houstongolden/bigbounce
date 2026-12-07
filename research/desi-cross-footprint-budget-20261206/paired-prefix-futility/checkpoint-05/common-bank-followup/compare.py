"""Compare common-bank and nested-prefix error ratios in all 14 archived banks."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

def crossed_variance(cells, q, l):
    """Estimate coefficients on the same bank, then apply the requested allocation."""
    n, m = cells.shape[:2]
    row = cells.mean(axis=1)
    col = cells.mean(axis=0)
    residual = cells - row[:, None] - col[None, :] + cells.mean(axis=(0, 1))
    interaction = (residual**2).sum(axis=(0, 1)) / ((n - 1)*(m - 1))
    var = ((row.var(axis=0, ddof=1) - interaction/m)/q
           + (col.var(axis=0, ddof=1) - interaction/n)/l
           + interaction/(q*l))
    if not np.all(np.isfinite(var) & (var > 0)):
        raise ValueError("Nonpositive or invalid variance estimate")
    return var

def compare(path):
    payload = path.read_bytes()
    cap = path.stem.split("-")[1]
    gate = json.loads(path.with_name(f"{cap}-gates.json").read_text())
    if sha256(payload).hexdigest() != gate["raw_sha256"]:
        raise ValueError(f"Bank hash differs for {path}")
    data = json.loads(payload)
    cells = np.asarray(data["counts_minus_fkp_points"])
    if cells.shape != (48, 32, 9):
        raise ValueError(f"Unexpected bank shape for {path}")
    frozen = np.sqrt(crossed_variance(cells[:48,:24], 48, 24)
                     / crossed_variance(cells[:32,:32], 32, 32))
    np.testing.assert_allclose(frozen, gate["all_se_ratios"], rtol=2e-12)
    shared = np.sqrt(crossed_variance(cells, 48, 24) / crossed_variance(cells, 32, 32))
    return {
        "trial": gate["trial"], "cap": gate["footprint"], "raw_sha256": gate["raw_sha256"],
        "nested": frozen.tolist(), "common": shared.tolist(),
        "common_largest_shell": int(np.argmax(shared)) + 1,
        "paint_pass": gate["gates"]["paint_budget"],
    }

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("banks", type=Path, nargs="+")
args = parser.parse_args()
rows = sorted((compare(path) for path in args.banks), key=lambda row:(row["trial"],row["cap"]))
if [(row["trial"],row["cap"]) for row in rows] != [(n,cap) for n in range(1,8) for cap in ("NGC","SGC")]:
    raise ValueError("Expected each of the 14 frozen public banks exactly once")
print(json.dumps(rows, indent=2, allow_nan=False))
