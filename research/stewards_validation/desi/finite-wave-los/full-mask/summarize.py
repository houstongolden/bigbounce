"""Read a saved full-mask receipt and print mesh sensitivity by shell."""
import json
from pathlib import Path

import numpy as np

receipt = json.loads(Path(__file__).with_name("results.json").read_text())
meshes = receipt["meshes"]
assert [(m["nmesh"], m["shift_cell"]) for m in meshes] == [(48, 0), (48, .5), (96, 0), (96, .5)]
print(receipt["provenance"])
print(receipt["direct_checks"])
for pole in ("P0", "P2"):
    exact = np.array([mesh["poles"][pole]["exact"] for mesh in meshes])
    rank = np.array([mesh["poles"][pole]["rank_one"] for mesh in meshes])
    delta = rank - exact
    print(pole, "shell, exact96, rank96, four discrepancies, max relative spread")
    spread = np.max(abs(delta - delta[2]), axis=0) / abs(delta[2])
    for j in range(9):
        print(j + 1, *[f"{v:.8g}" for v in (exact[2,j], rank[2,j], *delta[:,j], spread[j])])
    same_sign = np.all(np.sign(delta[:, 0]) == np.sign(delta[2, 0]))
    print("First-shell frozen sign gate:", bool(same_sign and spread[0] <= .25))
