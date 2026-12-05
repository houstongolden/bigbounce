"""Plot calibration uncertainty and the cost of withholding directional calls."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

HERE = Path(__file__).resolve().parent
receipt = json.loads((HERE / "adaptive-sign-nocall-results.json").read_text())
n = receipt["evaluation_trials_per_cell"]
methods = ("normal", "nominal_rank", "grid_rank")
labels = ("Normal cutoff", "Nominal-cell rank", "All-cell rank")
null = [row for row in receipt["evaluation"] if not row["injection"]]
endpoints = [row for row in receipt["evaluation"] if row["injection"]]
fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
fig.subplots_adjust(left=.15, right=.97, bottom=.20, top=.70, wspace=.50)
fig.text(.12, .92, "Calibrating a DESI sign decision across nuisance settings",
         fontsize=19, weight="bold", color="#152b3f")
fig.text(.12, .853, "27 synthetic cells · Fixed mock-1 windows · Independent training and evaluation draws",
         fontsize=10.5, color="#43566e")
for i, method in enumerate(methods):
    scores = [(n - row["adaptive_calibrated"][method]["no_call"]) / n for row in null]
    axes[0].scatter(scores, [i] * len(scores), color="#387a80", alpha=.20, s=38)
    axes[0].scatter([np.mean(scores)], [i], color="#174e5d", s=36, marker="D", zorder=3)
    fractions = [sum(row["adaptive_calibrated"][method][outcome] for row in endpoints) / (n * len(endpoints))
                 for outcome in ("correct", "wrong", "no_call")]
    start = 0
    for width, color, label in zip(fractions, ("#387a80", "#a44e30", "#d8e0e9"), ("Correct", "Wrong", "No call")):
        axes[1].barh(i, width, left=start, height=.52, color=color, label=label if i == 0 else None)
        start += width
axes[0].axvline(receipt["rank_cutoff_null_probability_bound"], linewidth=1, linestyle="--", color="#8092a1")
axes[0].set_xlabel("Any call at zero contrast")
axes[1].set_xlabel("Decisions across injected −40 and +40")
axes[1].legend(loc="upper left", bbox_to_anchor=(-.04, -.27), frameon=False, ncol=3)
for ax in axes:
    ax.set_yticks(range(3), labels)
    ax.set_ylim(2.55, -.55)
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.spines[:].set_visible(False)
    ax.tick_params(axis="both", length=0, pad=7, labelcolor="#40536a")
axes[0].set_title("Null calls by cell", loc="left", pad=12, weight="bold")
axes[1].set_title("Endpoint calls", loc="left", pad=12, weight="bold")
axes[0].set_xlim(-.004, max(.10, .0125 + max(
    (n - row["adaptive_calibrated"][method]["no_call"]) / n for row in null for method in methods)))
axes[1].set_xlim(0, 1)
fig.text(.12, .048, "Diamonds show cell means. The dashed line is the marginal rank bound for the all-cell rule.",
         fontsize=9, color="#43566e")
fig.savefig(HERE / "adaptive-sign-nocall.png", dpi=180, facecolor="white")
