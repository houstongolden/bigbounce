"""Show signed third-harmonic outcomes of the four restart controls."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT/"cubic-preparation-controls.json").read_text())["DOP853"]["results"]
ground, ink, muted = "#101a29", "#edf3fc", "#a3b3c9"
choices = {
    "full_carry": ("Carry full state", "#bfd8ff"),
    "clear_higher": ("Clear higher orders", "#e9af79"),
    "replace_linear": ("Replace linear wave", "#f1a7b3"),
    "fresh": ("Replace both", "#8bcbbf"),
}

fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.5), sharey=True, facecolor=ground)
fig.subplots_adjust(left=.23, right=.96, top=.73, bottom=.20, wspace=.22)
for axis, phase in zip(axes, ("displacement", "velocity"), strict=True):
    axis.set_facecolor(ground)
    axis.set_title(phase.capitalize() + " input", loc="left", color=ink, fontsize=14, pad=10)
    axis.set_xscale("symlog", linthresh=100)
    axis.set_xlim(-5e4, 2e6)
    axis.set_xticks([-1e4, -1e2, 0, 1e2, 1e4, 1e6])
    axis.set_yticks([2, 0], ["Restart at −5.1", "Restart at −4.7"])
    axis.set_ylim(-.7, 2.7)
    axis.tick_params(axis="both", length=0, colors=muted)
    axis.grid(axis="x", color="#304159", linewidth=.8)
    axis.axvline(0, color=muted, linewidth=1)
    for spine in axis.spines.values():
        spine.set_visible(False)
    for center, row in zip((2, 0), (row for row in data if row["phase"] == phase), strict=True):
        for offset, (key, (_, color)) in zip((.39, .13, -.13, -.39), choices.items(), strict=True):
            coefficient = row["outgoing"][key]
            axis.scatter(coefficient, center+offset, color=color, s=43, linewidths=0, zorder=3)

fig.text(.072, .92, "The outgoing sign depends on what is reset",
         fontsize=22, color=ink, weight="bold")
fig.text(.072, .86, "Signed third-harmonic coefficient in a fixed smooth-bridge model",
         fontsize=11, color=muted)
fig.text(.56, .11, "Symmetric log scale", fontsize=10, color=muted, ha="center")
for x, (label, color) in zip((.14, .33, .54, .76), choices.values(), strict=True):
    fig.text(x, .055, "●  " + label, fontsize=10, color=color)
fig.savefig(ROOT/"cubic-preparation-controls.png", dpi=170, facecolor=ground)
