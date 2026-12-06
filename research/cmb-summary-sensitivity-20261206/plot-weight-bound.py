"""Render the certified Gaussian summary bounds."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

data = json.loads(Path("weight-bound.json").read_text())
fig, ax = plt.subplots(figsize=(8.4, 4.9), facecolor="#f8fafc")
ax.set_facecolor(fig.get_facecolor())
ink = "#12283e"
for bound, color, label in [(0., "#235a91", "No added angle offset"),
                           (.05, "#a7502a", "Shared offset bounded by 0.05°")]:
    rows = [row for row in data["cases"] if row["offset_bound_deg"] == bound]
    ax.plot([r["rho_ceiling"] for r in rows], [r["upper_margin"] for r in rows],
            color=color, linewidth=2.7, label=label)
    knee = rows[0]["sharp_threshold_rho"]
    ax.plot(knee, rows[-1]["upper_margin"], "o", color=color, ms=6)
ax.axhline(3, linestyle="--", linewidth=1.2, color="#67798a")
ax.text(.49, 3.015, "3σ threshold", ha="right", va="bottom", fontsize=10, color=ink)
ax.set(xlim=(0, .5), ylim=(2.12, 3.12), xlabel="Upper bound on cross-experiment error correlation",
       ylabel="Best worst-case Gaussian null margin (σ)")
ax.xaxis.set_major_locator(MultipleLocator(.10))
ax.yaxis.set_major_locator(MultipleLocator(.20))
ax.grid(axis="y", alpha=.2)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, loc="center right")
fig.text(.12, .94, "Reweighting cannot recover a 3σ margin", color=ink, weight="bold", fontsize=18)
fig.text(.12, .875, "One weight across seven Planck treatments and the fixed ACT summary.", color=ink, fontsize=10)
fig.text(.12, .025, "Dots mark where ACT alone first attains the bound.", color=ink, fontsize=9)
fig.subplots_adjust(left=.12, right=.965, top=.82, bottom=.19)
fig.savefig("weight-bound.png", dpi=175, facecolor=fig.get_facecolor())
