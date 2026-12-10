import json
import math

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import binom

from analyze import ALPHA, ROOT, RHO, TAU, moments

result = json.loads((ROOT / "result.json").read_text())
best = result["cases"]["least_banks_in_planning_grid"]
pairs = np.arange(3, 43)
mocks = 2 * pairs
cutoff = binom.isf(ALPHA, pairs, 0.5)
colors = {"dark": "#193146", "slate": "#576d80", "teal": "#007f75", "orange": "#a64b2a"}

plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": colors["dark"],
                     "axes.labelcolor": colors["dark"], "axes.titlecolor": colors["dark"],
                     "xtick.color": colors["slate"], "ytick.color": colors["slate"]})
fig, (left, right) = plt.subplots(1, 2, figsize=(10.6, 4.8), gridspec_kw={"width_ratios": [0.82, 1.5]})
fig.subplots_adjust(left=.095, right=.97, top=.70, bottom=.23, wspace=.40)
fig.text(.095, .93, "This DESI sign test needs at least ten mocks", fontsize=18, weight="bold")
fig.text(.095, .86, "Cross-batch signs of disjoint mock contrasts · planning model with between-mock log SD 0.15",
         fontsize=9.3, color=colors["slate"])

short = pairs[:6]
minimum = 100 * np.exp2(-short.astype(float))
left.bar(2 * short, minimum, width=1.15, color=[colors["orange"] if item > 5 else colors["teal"] for item in minimum])
left.axhline(5, color=colors["slate"], linestyle="--", linewidth=1.0)
left.annotate("6.25%", (8, minimum[1]), xytext=(8, 7.5), ha="center", color=colors["orange"])
left.set(xlabel="Mocks", ylabel="Minimum one-sided p (%)", title="Exact p-value resolution", ylim=(0, 14), xticks=2 * short)

for banks, color in ((10, colors["slate"]), (best["banks_per_cap_per_batch"], colors["teal"])):
    variance = sum(moments.series_variance(banks, r) for r in RHO)
    probability = .5 + math.asin(TAU**2 / (TAU**2 + variance)) / math.pi
    right.plot(mocks, 100 * binom.sf(cutoff, pairs, probability), color=color, linewidth=1.6,
               label=f"{banks} banks per cap per batch")
right.axhline(80, color=colors["slate"], linestyle="--", linewidth=1.0)
right.scatter([best["mocks"]], [100 * best["gaussian_planning_power"]], color=colors["teal"], zorder=3, s=24)
right.annotate("60 mocks · 11,760 banks", (best["mocks"], 100 * best["gaussian_planning_power"]),
               xytext=(30, 94), color=colors["teal"], arrowprops={"arrowstyle": "-", "color": colors["teal"]})
right.set(xlabel="Mocks", ylabel="Modeled power (%)", title="Power under Gaussian contrasts", ylim=(0, 101))
right.legend(loc="upper left", bbox_to_anchor=(0, -.27), frameon=False, fontsize=8)
for axis in (left, right):
    axis.spines[["top", "right"]].set_visible(False)
    axis.spines[["left", "bottom"]].set_color("#adbeca")
    axis.grid(axis="y", alpha=.20)
    axis.set_axisbelow(True)
fig.savefig(ROOT / "concordance.png", dpi=180, facecolor="white", metadata={"Software": "Matplotlib"})
