"""Plot the competing local minima and their objective ordering."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
doc = json.loads((HERE / "results.json").read_text())
crossings = [row for row in doc["results"] if row["crossings"]]
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
    "axes.spines.right": False, "axes.labelcolor": "#253043", "text.color": "#192331",
    "axes.edgecolor": "#9aa7b7", "xtick.color": "#47566b", "ytick.color": "#47566b",
})
fig, axs = plt.subplots(2, 2, figsize=(10, 6.2), sharex="col",
                        gridspec_kw={"height_ratios": [2, 1]})
fig.subplots_adjust(left=.105, right=.975, top=.79, bottom=.16, hspace=.16, wspace=.30)
fig.text(.105, .94, "Covariance noise can switch the fitted minimum", fontsize=20, weight="bold")
fig.text(.105, .89, "DESI development mock 1 · Fixed bandpowers · Two selected synthetic covariance paths",
         fontsize=10.5, color="#47566b")
colors = ["#14686a", "#b64331"]
for col, row in enumerate(crossings):
    top, bottom = axs[:, col]
    t = np.array([p["fraction"] for p in row["path"]])
    p = row["path"]
    root = row["crossings"][0]
    for ax in (top, bottom):
        ax.axvline(root["fraction"], color="#8190a3", lw=1, alpha=.65)
        ax.set_xlim(.5, 1.007)
        ax.set_xticks([.5, .6, .7, .8, .9, 1])
    for key, color, label in zip(("forward", "backward"), colors, ("From population fit", "From sample fit")):
        top.plot(t, [q[key] for q in p], color=color, lw=2.0, label=label)
    top.scatter([root["fraction"]]*2, root["solutions"], color=colors, zorder=3, edgecolor="white", s=52)
    top.set_title(f"Training stream {row['stream']}", loc="left", fontsize=11, weight="bold", pad=10)
    top.set_ylim(-12, 118)
    bottom.axhline(0, color="#718096", lw=.8)
    gaps = np.array([q["gap"] for q in p])
    bottom.plot(t, gaps, color="#334a72", lw=1.8)
    bottom.scatter(root["fraction"], 0, color="#334a72", s=35, zorder=3)
    bottom.set_xlabel("Sample covariance fraction")
axs[0, 0].set_ylabel("High minus low fₙₗ")
axs[1, 0].set_ylabel("Difference in χ²")
handles, labels = axs[0, 0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower left", bbox_to_anchor=(.095, .015), frameon=False, ncol=2)
fig.savefig(HERE / "covariance-crossings.png", dpi=200, facecolor="white")
