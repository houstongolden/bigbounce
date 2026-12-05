"""Plot paired correct-direction rates for the measured cutoff trade-off."""

import json
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
receipt = json.loads((HERE / "reusable-sign-results.json").read_text())
rows = [row for row in receipt["evaluation"] if row["contrast"]]
n = receipt["evaluation_size"]
names = ["Nominal", "Low bias ↓ · high bias ↑", "Low bias ↑ · high bias ↓"]
ordinary_color, reusable_color = "#3152a1", "#b54e39"
fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), layout="constrained", sharex=True, sharey=True)
fig.suptitle("Reusing the cutoff reduces correct DESI sign calls",
             x=0.03, ha="left", fontsize=16, fontweight="bold", color="#15243c")

largest = max(100 * row["calls"]["ordinary"]["correct"] / n for row in rows)
for contrast, ax in zip((-40, 40), axes):
    group = [row for row in rows if row["contrast"] == contrast]
    for y, row in enumerate(group):
        ordinary, reusable = (100 * row["calls"][key]["correct"] / n for key in ("ordinary", "reusable"))
        ax.hlines(y, reusable, ordinary, color="#9199a9", linewidth=2)
        ax.scatter(ordinary, y, color=ordinary_color, s=55, zorder=2,
                   label="Ordinary cutoff" if y == 0 else None)
        ax.scatter(reusable, y, color=reusable_color, s=55, zorder=3,
                   label="Reusable cutoff" if y == 0 else None)
    ax.set(title=f"Injected contrast {contrast:+d}", xlabel="Correct calls (%)", xlim=(-0.5, largest + 2),
           yticks=range(len(names)), yticklabels=names, ylim=(2.55, -0.55))
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
handles, labels = axes[1].get_legend_handles_labels()
fig.legend(handles, labels, loc="outside lower center", ncols=2, fontsize=9, frameon=False)
fig.savefig(HERE / "reusable-sign.png", dpi=160, facecolor="white", metadata={"Software": "Matplotlib"})
