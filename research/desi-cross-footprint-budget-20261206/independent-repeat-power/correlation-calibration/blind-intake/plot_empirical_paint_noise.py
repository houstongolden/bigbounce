"""Render the conditional empirical paint-noise sensitivity figure."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


root = Path(__file__).resolve().parent
results = json.loads((root / "empirical-paint-noise.json").read_text())
fig, ax = plt.subplots(figsize=(8, 4.4), layout="constrained")
ax.axvline(1, color="#666666", linestyle="--", linewidth=1)
labels = []
for cap, color in (("north", "#146d79"), ("south", "#9b4832")):
    for batch in results["caps"][cap]["batches"]:
        row = len(labels)
        labels.append(f"{cap.title()} · {batch['banks_per_batch']} banks")
        low, high = batch["leave_one_bank_out_recalibrated_ratio_range"]
        ax.hlines(row, low, high, color=color, alpha=0.6, linewidth=2)
        ax.scatter(batch["variance_over_gaussian"], row, color=color, zorder=3)

ax.set(yticks=range(len(labels)), yticklabels=labels,
       xlabel="Resampled variance / Gaussian variance",
       title="DESI shell 9 · paint-noise sensitivity on released EZmock 1")
ax.invert_yaxis()
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(axis="y", length=0)
fig.legend(handles=[
    Line2D([], [], marker="o", color="#333333", linestyle="none", label="All 40 source banks"),
    Line2D([], [], color="#777777", label="One-bank deletion, both estimates refit"),
    Line2D([], [], linestyle="--", color="#666666", label="Gaussian reference"),
], loc="outside lower center", frameon=False, ncols=3, fontsize=8)
fig.savefig(root / "empirical-paint-noise.png", dpi=180)
