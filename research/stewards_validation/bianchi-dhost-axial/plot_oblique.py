"""Plot the directional minimum characteristic speeds of the sheared branch."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).parent
rows = json.loads((root/"oblique-results.json").read_text())["principal_screen"]
edge = json.loads((root/"directional-boundary.json").read_text())["entry_angle_deg_at_first_resolved_zero"]

background, panel = "#10171c", "#131e24"
ink, subtle = "#f0f5f7", "#a7b9c6"
mint, peach = "#80cdbd", "#f9aa89"
fig, axes = plt.subplots(1, 2, figsize=(11, 4.7), facecolor=background)
for ax, poly, color, title in zip(axes, ("mixed", "x3"), (peach, mint),
                                  ("Mixed correction", "Cubic correction"), strict=True):
    data = rows["one_percent_shear_"+poly]
    ax.set_facecolor(panel)
    ax.set_title(title, loc="left", color=ink, fontsize=13, pad=12)
    ax.tick_params(colors=subtle)
    ax.set_xticks([0, 30, 60, 90], ["0°", "30°", "60°", "90°"])
    ax.set_xlabel("Wavevector angle at entry", color=subtle, labelpad=10)
    ax.set_ylabel("Minimum characteristic speed squared", color=subtle, labelpad=8)
    ax.grid(axis="y", color=ink, alpha=.15)
    ax.set_xlim(0, 90)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.plot([r["entry_angle_deg"] for r in data],
            [r["sampled_min_speed_squared"] for r in data], color=color, linewidth=2.4)
axes[0].axhspan(-.012, 0, color=peach, alpha=.14)
axes[0].axhline(0, color=subtle, linestyle=":", linewidth=1.1)
axes[0].axvline(edge, color=subtle, linestyle=":", linewidth=1.1)
axes[0].set_ylim(-.012, .034)
axes[0].annotate(f"Sign change near {edge:.1f}°", (edge, 0), xytext=(20, -.0095),
                 color=ink, fontsize=10, arrowprops={"arrowstyle":"-", "color":subtle})
axes[1].axhline(0, color=subtle, linestyle=":", linewidth=1.1)
axes[1].set_ylim(-.025, .48)
fig.text(.09, .905, "The mixed correction loses directional gradient stability",
         color=ink, fontsize=18, weight="bold")
fig.text(.09, .84, "Positive-g DHOST reconstruction · 1% incoming shear · shaded region marks negative speed squared",
         color=subtle, fontsize=10)
fig.text(.09, .025, "Minimized over the sampled background interval. The two panels use different y-axis ranges.",
         color=subtle, fontsize=9)
fig.subplots_adjust(left=.105, right=.97, top=.74, bottom=.205, wspace=.33)
fig.savefig(root/"oblique-stability.png", dpi=160, facecolor=background)
