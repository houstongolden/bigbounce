"""Plot the pilot and confirmation bounds on the same percent scale."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parent
pilot, confirmation = [json.loads((ROOT / name).read_text()) for name in
                       ("results.json", "confirmation.json")]
labels = ["North, low latitude", "North, high latitude", "South, low latitude",
          "South, high latitude"]
fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.0), dpi=160, sharey=True)
fig.patch.set_facecolor("#fbfaf7")
fig.suptitle("Fourier lattice vs. angular continuum", color="#152433",
             x=.18, ha="left", fontsize=17, fontweight="bold")
for ell, ax in enumerate(axes):
    ax.set_facecolor("#fbfaf7")
    for report, gap, color, marker, label in (
        (pilot, -.11, "#627386", "o", "Pilot · 4,096 draws per region"),
        (confirmation, .11, "#087466", "D", "Confirmation · 16,384 draws per region"),
    ):
        points = [100 * v["peak_fraction_simultaneous_upper_bound"][ell]
                  for v in report["regions"].values()]
        ax.scatter(points, np.arange(4) + gap, color=color, marker=marker,
                   s=32, label=label, zorder=3)
    ax.axvline(1, linewidth=1, color="#962f21", linestyle="--", label="Prespecified 1% threshold")
    ax.set_yticks(np.arange(4), labels)
    ax.set_xlim(0, 1.52)
    ax.set_xticks([0, .25, .5, .75, 1, 1.25, 1.5])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}%"))
    ax.set_ylim(3.6, -.6)
    ax.grid(axis="x", alpha=.19)
    ax.tick_params(length=0, labelsize=9)
    ax.spines[["top", "left", "right", "bottom"]].set_visible(False)
    ax.set_title(("Monopole ℓ = 0", "Quadrupole ℓ = 2")[ell], loc="left",
                 color="#152433", fontsize=12)
fig.subplots_adjust(left=.181, right=.973, top=.79, bottom=.24, wspace=.16)
handles, captions = axes[-1].get_legend_handles_labels()
fig.legend(handles, captions, loc="lower center", bbox_to_anchor=(.55, .095),
           frameon=False, ncol=3, fontsize=8)
fig.text(.181, .055, "Simultaneous 95% upper bound as a share of each region’s native peak.",
         color="#344454", fontsize=8.7)
fig.savefig(ROOT / "desi-tagged-lattice.png", facecolor=fig.get_facecolor())
