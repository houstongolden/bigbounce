"""Plot both descriptive endpoints of the verified public tranche."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

root = Path(__file__).parent
result = json.loads(Path(sys.argv[1]).read_text())
if (result.get("status"), result.get("completed_banks"), result.get("primary_shell")) != (
        "verified_complete", 40, 9):
    raise ValueError("Expected the complete frozen public reduction")
shells = result["shells"]
if [row["shell"] for row in shells] != list(range(1, 10)):
    raise ValueError("Unexpected shell order")

blue, orange, ink = "#34658e", "#a45726", "#192f42"
plt.rcParams.update({"font.size":11, "axes.labelcolor":ink, "text.color":ink,
                     "axes.spines.top":False, "axes.spines.right":False})
fig, panels = plt.subplots(1, 2, figsize=(10, 5.25), layout="constrained")
fig.suptitle("Repeatability on one public DESI mock", fontsize=17, fontweight="bold",
             x=.019, ha="left")
variants = [
    ("prefix_correlation", "correlation_bootstrap_percentile_95", "Paired correlation",
     .8272, "Prior South shell 9 planning value"),
    ("challenger_to_reference_sd_ratio", "sd_ratio_bootstrap_percentile_95",
     "Challenger / reference SD", 1.05, "Prior SD ratio ceiling"),
]
for panel, (point, interval, name, planning, planning_label) in zip(panels, variants):
    panel.axhline(planning, color="#557180", linestyle="--", linewidth=1)
    for shell in shells:
        number = shell["shell"]
        value = shell[point]
        bounds = shell[interval]["interval"]
        color = orange if number == 9 else blue
        if bounds is not None:
            panel.vlines(number, bounds[0], bounds[1], color=color, linewidth=1.8, alpha=.8)
        if value is not None:
            panel.scatter(number, value, color=color, zorder=3, s=34)
    panel.set(xlim=(.5,9.5), xticks=range(1,10), xlabel="Radial shell")
    panel.set_title(name, loc="left", pad=10, fontweight="bold")
    panel.legend(handles=[
        Line2D([0],[0], color=blue, marker="o", lw=0, label="Estimate and paired 95% interval"),
        Line2D([0],[0], color=orange, marker="o", lw=0, label="Primary shell 9"),
        Line2D([0],[0], color="#557180", ls="--", label=planning_label),
    ], loc="upper left", bbox_to_anchor=(0, -.14), fontsize=8, frameon=False)
fig.savefig(root/"south-repeat-calibration.png", dpi=180, facecolor="white")
