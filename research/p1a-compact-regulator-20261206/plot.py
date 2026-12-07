"""Plot the scalar ratios computed by evaluate.py."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rows = json.loads(Path("result.json").read_text())["profiles"]
values = [row["absolute_scalar_ratios_at_planck_ceiling"]["9"] for row in rows]
colors = {"physical": "#1f5b74", "magnitude": "#a44528"}
figure, axis = plt.subplots(figsize=(8.8, 3.9), layout="constrained")
axis.axvline(0, color="#babfc5", linewidth=1)
axis.axvline(1, color="#575e65", linestyle="--", linewidth=1.2, label="Attractive bifurcation")
axis.scatter([-x for x in values], range(4), c=colors["physical"], s=80,
             label="Repulsive scalar coefficient", zorder=3)
axis.scatter(values, range(4), facecolors="white", edgecolors=colors["magnitude"], linewidths=2,
             s=80, label="Absolute-value diagnostic", zorder=3)
axis.set(yticks=range(4), yticklabels=["Sharp", "Linear", "Quadratic", "Smooth compact"],
         xlabel="Scalar coefficient divided by its profile’s critical attractive coupling", xlim=(-2.55, 2.55),
         ylim=(3.5, -0.5))
axis.set_title("The threshold shifts with the cutoff profile", loc="left", fontweight="bold", fontsize=15, pad=12)
axis.spines[["left", "right", "top"]].set_visible(False)
axis.tick_params(axis="y", length=0)
axis.grid(axis="x", alpha=0.14)
axis.legend(loc="lower center", bbox_to_anchor=(0.5, -0.32), ncol=3, frameon=False, fontsize=8.5)
figure.savefig("scalar-cutoff-profiles.png", dpi=170, facecolor="white")
