"""Draw signed contributions on a logarithmic magnitude axis."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator, NullFormatter

ROOT = Path(__file__).resolve().parent
WINDOWS = {
    "before_bridge": ("Before bridge", "#bfd8ff"),
    "bridge": ("During bridge", "#e9af79"),
    "after_bridge": ("After bridge", "#8bcbbf"),
}

rows = json.loads((ROOT/"cubic-window-attribution.json").read_text())["results"]
ground = "#101a29"
text = "#edf3fc"
muted = "#a3b3c9"

fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.5), sharex=True, sharey=True, facecolor=ground)
fig.subplots_adjust(left=.25, right=.97, top=.74, bottom=.18, wspace=.14)
for axis, phase in zip(axes, ("displacement", "velocity"), strict=True):
    axis.set_facecolor(ground)
    axis.set_xscale("log")
    axis.set_xlim(.00065, 30000)
    axis.set_ylim(-.65, 3.12)
    axis.set_title(phase.capitalize() + " input", loc="left", color=text, fontsize=14, pad=12)
    axis.set_xlabel("Absolute contribution to exit curvature", color=muted, fontsize=10, labelpad=10)
    axis.grid(axis="x", color="#304159", linewidth=.8)
    axis.xaxis.set_major_locator(LogLocator(base=10, numticks=6))
    axis.xaxis.set_minor_formatter(NullFormatter())
    axis.set_yticks([2.3, 0.6], ["Half-width 0.01", "Half-width 0.02"])
    axis.tick_params(axis="both", length=0, colors=muted)
    for spine in axis.spines.values():
        spine.set_visible(False)

    for center, row in zip((2.3, .6), (row for row in rows if row["phase"] == phase), strict=True):
        for offset, (key, (_, color)) in zip((.34, 0., -.34), WINDOWS.items(), strict=True):
            value = row["forward"][key]
            y = center + offset
            axis.scatter(abs(value), y, s=45, color=color, linewidths=0, zorder=3)
            axis.annotate(f"{value:+.4g}", (abs(value), y), color=color, fontsize=10,
                          xytext=((-8 if abs(value) > 100 else 8), 0), textcoords="offset points",
                          va="center", ha=("right" if abs(value) > 100 else "left"))

fig.text(.07, .92, "Where the outgoing third harmonic was sourced", color=text, fontsize=22, weight="bold")
fig.text(.07, .86, "Four classical axial preparations through a smooth bounce bridge", color=muted, fontsize=12)
for x, (label, color) in zip((.23, .46, .7), WINDOWS.values(), strict=True):
    fig.text(x, .052, "●  " + label, color=color, fontsize=11)
fig.savefig(ROOT/"cubic-window-attribution.png", dpi=170, facecolor=ground)
