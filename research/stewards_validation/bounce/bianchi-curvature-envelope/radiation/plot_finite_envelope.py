"""Plot fixed and renormalized cutoffs for the finite-shear radiation probe."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

directory = Path(__file__).resolve().parent
data = json.loads((directory/"finite-envelope-results.json").read_text())
threshold = next(row["radiation_threshold"] for row in data["fixed_cutoff_isotropic_turning_exclusions"]
                 if row["factor"] == 2.)
fig, ax = plt.subplots(figsize=(8.3, 4.5), layout="constrained")
for reference, label, color in (
    ("fixed_dust_reference", "Fixed cutoff at twice the dust reference", "#086b62"),
    ("same_radiation_reference", "Cutoff reset to twice each isotropic scale", "#5b4d9d"),
):
    pairs = []
    for row in data["runs"]:
        cut = next(cut for cut in row["cutoffs"] if cut["reference"] == reference and cut["factor"] == 2.)
        if cut["shear_limit"] is not None:
            pairs.append((row["radiation"], cut["shear_limit"]))
    key = "fixed" if reference == "fixed_dust_reference" else "normalized"
    curve = [(point["radiation"], point[key]) for point in data["factor_two_visualization_grid"]
             if point[key] is not None]
    if key == "fixed":
        curve.append((threshold, 0.))
    ax.plot(*zip(*curve), color=color, label=label, linewidth=1.7)
    ax.plot(*zip(*pairs), "o", color=color, markersize=4.5)
ax.axvspan(threshold, 1.03, color="#e8dfd6")
ax.annotate("Fixed cutoff exceeded\nat the isotropic bounce", xy=(threshold, .19), xytext=(.88, .19),
            ha="right", va="center", arrowprops={"arrowstyle": "-", "color": "#6f5640"}, fontsize=10)
ax.set(xlim=(-.035, 1.03), ylim=(0, .52), xlabel="Conserved radiation amplitude C  (A = B = M = 1)",
       ylabel="Maximum shear fraction")
ax.set_title("Radiation tightens the shear bound at a fixed cutoff", loc="left", pad=14, fontweight="bold")
ax.legend(loc="upper right", frameon=False, fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=.2)
fig.savefig(directory/"finite-radiation-cutoffs.png", dpi=180)
