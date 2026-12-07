"""Display the observed gate ratios by footprint and repeated paint trial."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("gates", type=Path, nargs="+")
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
results = [json.loads(path.read_text()) for path in args.gates]
trials = sorted({result["trial"] for result in results})
palette = ("#305f83", "#ad5130", "#238372", "#725aa0", "#82552b")
names = ("First-shell SE", "Greatest shell SE", "Summed painting time")
limits = (.95, 1.05, 1)

all_relative = []
figure, axes = plt.subplots(1, 2, figsize=(9.8, 3.8), layout="constrained", sharex=True)
for column, (cap, name) in enumerate((("NGC", "North Galactic Cap"), ("SGC", "South Galactic Cap"))):
    axis = axes[column]
    axis.axvline(1, color="#61666b", linestyle="--", linewidth=1.1)
    for result in (result for result in results if result["footprint"] == cap):
        trial = result["trial"]
        index = trials.index(trial)
        offset = (index - (len(trials) - 1) / 2) * .16
        relative = (
            result["first_shell_se_ratio"] / limits[0],
            result["greatest_se_ratio"] / limits[1],
            result["paint_seconds_challenger"] / result["paint_seconds_balanced"],
        )
        all_relative.extend(relative)
        axis.plot(relative, [row + offset for row in range(len(names))], linestyle="none",
                  marker="o", color=palette[index % len(palette)], label=f"Trial {trial}", markersize=7)
    axis.set(title=name, yticks=range(len(names)), yticklabels=names)
    axis.set_ylim(2.5, -.5)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.tick_params(axis="y", length=0, labelleft=column == 0)
    axis.annotate("Pass limit", xy=(1, 1), xycoords=("data", "axes fraction"),
                  xytext=(0, 4), textcoords="offset points", ha="center", color="#50575d", fontsize=9)
axes[0].set_xlim(min(.65, min(all_relative) - .02), max(1.04, max(all_relative) + .02))
axes[0].legend(frameon=False, loc="lower left", ncols=len(trials), bbox_to_anchor=(0, 1.20))
figure.supxlabel("Observed ratio divided by its frozen pass limit")
figure.savefig(args.output, dpi=175)
