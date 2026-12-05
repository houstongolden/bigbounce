"""Plot the finitely separated tagged random pairs in native spectrum bins."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
results = json.loads((HERE / "radial-pair-results.json").read_text())
k = results["k"]
fig, axes = plt.subplots(1, 2, figsize=(11, 4.25), layout="constrained")
fig.suptitle("Radial offsets make shared random-pair terms scale dependent", x=0.025,
             ha="left", fontsize=16, fontweight="bold", color="#172941")
cases = (("coincident", "Coincident in 3D", "#647388"),
         ("offset_50", "Radial offset 50 h⁻¹ Mpc", "#3265aa"),
         ("offset_150", "Radial offset 150 h⁻¹ Mpc", "#9f5036"),
         ("cyclic_reassignment", "Reassigned radii", "#007d78"))
for key, label, color in cases:
    powers = np.array(results["cases"][key]["lattice_multipoles_ab"])
    for ell, panel in enumerate(axes):
        panel.plot(k, powers[:, ell], marker="o", linewidth=1.7, markersize=3, label=label, color=color)

axes[0].set(title="Monopole", ylabel="Tagged-pair weight relative to zero separation")
axes[1].set(title="Quadrupole")
axes[1].legend(frameon=False, fontsize=8.5, loc="lower left")
for panel in axes:
    panel.set(xlabel="k (h Mpc⁻¹)", xlim=(0.002, 0.020))
    panel.spines[["top", "right"]].set_visible(False)
fig.savefig(HERE / "radial-pairs.png", dpi=160, facecolor="white", metadata={"Software": "Matplotlib"})
