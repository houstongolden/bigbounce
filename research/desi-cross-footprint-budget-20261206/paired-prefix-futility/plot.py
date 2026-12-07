"""Display observed ratios against their frozen thresholds."""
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

figure, axes = plt.subplots(len(results), 1, figsize=(8.4, 2.7 * len(results)), squeeze=False,
                           layout="constrained", sharex=True)
limits = (.95, 1.05, 1)
labels = ("First-shell SE", "Greatest shell SE", "Summed painting time")
all_relative = []
for result, (axis,) in zip(results, axes):
    actual = (result["first_shell_se_ratio"], result["greatest_se_ratio"],
              result["paint_seconds_challenger"] / result["paint_seconds_balanced"])
    values = [value / limit for value, limit in zip(actual, limits)]
    all_relative.extend(values)
    axis.axvline(1, color="#5b6572", linewidth=1.1, linestyle="--", label="Pass limit")
    for i, (relative, observed, cutoff) in enumerate(zip(values, actual, limits)):
        color = "#26717b" if relative <= 1 else "#b84b30"
        axis.plot(relative, i, marker="o", markersize=7, color=color)
        axis.annotate(f"{observed:.4f} / {cutoff:.2f}", (relative, i), xytext=(10, 0),
                      textcoords="offset points", va="center", color=color)
    name = {"NGC": "North Galactic Cap", "SGC": "South Galactic Cap"}[result["footprint"]]
    axis.set(title=f"Trial {result['trial']} · {name}", yticks=range(len(labels)), yticklabels=labels)
    axis.set_ylim(2.5, -.5)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.legend(frameon=False, loc="upper right")
axes[-1, 0].set_xlim(min(.72, min(all_relative) - .02), max(1.25, max(all_relative) + .16))
axes[-1, 0].set_xlabel("Observed ratio divided by the frozen pass limit")
figure.savefig(args.output, dpi=175)
