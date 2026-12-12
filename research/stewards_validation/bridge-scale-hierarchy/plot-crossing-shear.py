"""Plot the total scalar rate and its two longitudinal-constraint contributions."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

directory = Path(__file__).resolve().parent
records = json.loads((directory / "crossing-shear-receipt.json").read_text())
representatives = [r for r in records if r["method"] == "DOP853" and r["width"] == .01]
ink, ground, muted = "#19243a", "#f7f9fc", "#55647d"
plt.rcParams.update({
    "figure.facecolor": ground, "axes.facecolor": ground, "axes.labelcolor": ink,
    "text.color": ink, "xtick.color": ink, "ytick.color": ink, "font.size": 12,
    "axes.spines.top": False, "axes.spines.right": False,
})
fig, axes = plt.subplots(2, 1, figsize=(8, 7.2), sharex=True, layout="constrained")
fig.get_layout_engine().set(h_pad=.12, w_pad=.15)
fig.suptitle("Shear and lapse response across both scalar roots", fontweight="bold")
for ax, row, title in zip(axes, representatives, ("Incoming root", "Outgoing root"), strict=True):
    offsets, rate, shear, lapse, _ = np.array(row["scan"]).T
    ax.plot(1000*offsets, 1e4*rate, lw=2.6, color="#2157a0", label="Total scalar rate")
    ax.plot(1000*offsets, 1e4*shear, lw=1.7, color="#933965", linestyle="--", label="Shear term")
    ax.plot(1000*offsets, 1e4*lapse, lw=1.7, color="#307361", linestyle="-.", label="Lapse term")
    ax.axvline(0, lw=1, color="#acb5c3", linestyle=":")
    ax.axhline(0, lw=.7, color="#acb5c3")
    ax.scatter(0, 1e4*row["center_rate"], facecolor=ground, edgecolor="#2157a0", linewidth=1.7, zorder=4)
    ax.set_title(title, loc="left", fontsize=13)
    ax.set_xlim(-1.04, 1.04)
    for edge in ("bottom", "left"):
        ax.spines[edge].set_color(muted)

axes[0].legend(loc="lower center", bbox_to_anchor=(.5, 1.13), ncol=3, frameon=False, fontsize=10)
axes[-1].set_xlabel("Field offset from $P_X=0$ (×10⁻³)")
fig.supylabel("Field-clock rate per unit input tensor (×10⁻⁴)")
fig.savefig(directory / "crossing-shear.png", dpi=160)
