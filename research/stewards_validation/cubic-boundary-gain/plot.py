"""Render the coordinate and momentum gains from the checked scan."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator

HERE = Path(__file__).resolve().parent
receipt = json.loads((HERE / "receipt.json").read_text())
rows = receipt["sweep"]
scale = [row["k_over_reference_k"] for row in rows]
root = receipt["first_coordinate_zero"]["k_over_reference_k"]

fig, axes = plt.subplots(2, 1, sharex=True, figsize=(8.4, 6.1), layout="constrained")
fig.suptitle("How the incoming cubic state affects outgoing curvature", x=0.07, ha="left",
             fontweight="bold", fontsize=15)
for axis, field, label, color in zip(
    axes, ("coordinate_gain", "momentum_gain"),
    ("Coordinate gain", "Momentum gain"), ("#174881", "#88431C"), strict=True
):
    axis.plot(scale, [row[field] for row in rows], color=color, lw=2.3)
    axis.axvline(root, color="#626971", linestyle="--", lw=1.1)
    axis.axhline(0, color="#9FA7AE", linewidth=0.7)
    axis.set_ylabel(label)
    axis.spines[["top", "right"]].set_visible(False)
    axis.yaxis.set_minor_locator(AutoMinorLocator())
axes[0].scatter([root], [0], s=28, color="#174881", zorder=3)
axes[0].annotate(f"Coordinate gain vanishes at {root:.2f}", (root, 0), xytext=(51, -3.4),
                 arrowprops={"arrowstyle": "-", "color": "#626971"}, fontsize=9)
axes[1].scatter([root], [receipt["first_coordinate_zero"]["momentum_gain"]],
                s=28, color="#88431C", zorder=3)
axes[1].annotate("Momentum still changes the outcome", (root, receipt["first_coordinate_zero"]["momentum_gain"]),
                 xytext=(54, 0.014), arrowprops={"arrowstyle": "-", "color": "#626971"}, fontsize=9)
axes[1].set(xlim=(0, 160), xlabel="Comoving wavenumber / paper reference wavenumber")
fig.savefig(HERE / "boundary-gain.png", dpi=160, facecolor="white")
