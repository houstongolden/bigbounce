"""Render a four-region public DESI interaction figure in native peak units."""
import json
from pathlib import Path

import matplotlib.pyplot as plt

report = json.loads(Path("summary.json").read_text())
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.labelcolor": "#233249",
    "xtick.color": "#45536a", "ytick.color": "#45536a",
})
fig, grid = plt.subplots(2, 2, figsize=(11, 7.2), sharex=True)
fig.set_facecolor("#f8fafc")
for ax, region in zip(grid.flat, ("NGC_low", "NGC_high", "SGC_low", "SGC_high"), strict=True):
    rows = report["regions"][region]["shells"]
    k = [cell["k"] for cell in rows]
    for key, title, color, style in (
        ("factorized", "Cap-factorized", "#57677e", "--"),
        ("conditioned", "Sky-conditioned", "#087f8c", "-"),
    ):
        ax.plot(k, [row[key] for row in rows], linestyle=style, color=color, lw=1.85, label=title)
    ax.errorbar(k, [row["difference"] for row in rows], yerr=[row["sem"] for row in rows],
                color="#a04428", lw=1.5, marker="o", markersize=3.2, capsize=2, label="Interaction")
    cap, side = region.split("_")
    ax.set_title(f"{cap}  /  {side} Galactic latitude", loc="left", weight="bold", color="#192c45")
    ax.set_facecolor("#ffffff")
    ax.axhline(0, color="#a9b8c8", lw=1, zorder=0)
    ax.grid(axis="y", alpha=.16)
    ax.spines[["top", "right", "left", "bottom"]].set_visible(False)
    ax.tick_params(length=0, pad=5)
fig.text(.08,.949,"How sky–redshift dependence changes the DESI mock response",
         fontsize=20, weight="bold", color="#162940")
fig.text(.08,.908,"External DR1 weighted selection minus the mock-pooled reference",
         fontsize=11, color="#45536a")
handles, labels = grid[0,0].get_legend_handles_labels()
fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(.072,.885), ncol=3, frameon=False)
fig.supxlabel(r"Wave number $k$ [$h\,\mathrm{Mpc}^{-1}$]", x=.52, y=.081, fontsize=11, color="#233249")
fig.supylabel("Percentage points of the native regional peak", x=.025, fontsize=11, color="#233249")
fig.text(.08,.035,"Public DESI mock1, eight paired draws. Error bars are Monte Carlo standard errors.",
         fontsize=9, color="#45536a")
fig.subplots_adjust(left=.105, bottom=.15, right=.965, top=.79, hspace=.38, wspace=.23)
fig.savefig("angular-radial.png", dpi=190, facecolor=fig.get_facecolor())
