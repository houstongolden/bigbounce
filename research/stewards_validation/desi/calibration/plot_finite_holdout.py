"""Render the finite-holdout interpretation from its numerical receipt."""

import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "finite-holdout-results.json").read_text())
rank = next(row for row in data["rank"] if row["n"] == 499)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.labelcolor": "#293448", "text.color": "#15243c"})
fig, (density, budget) = plt.subplots(1, 2, figsize=(12, 4.8), layout="constrained",
                                      gridspec_kw={"width_ratios": [1.1, 1]})
fig.suptitle("What a 499-mock holdout can guarantee", x=0.03, ha="left", fontweight="bold", fontsize=18)
colors = ["#3152a1", "#b54e39"]
p = np.linspace(0.005, 0.10, 450)
for label, mode, color in zip(("Ordinary rank", "95% size guarantee"), ("ordinary", "assured"), colors):
    k = rank[mode]["rank"]
    opposite = rank["n"] + 1 - k
    normalizer = math.lgamma(k) + math.lgamma(opposite) - math.lgamma(k + opposite)
    pdf = np.exp((k - 1) * np.log(p) + (opposite - 1) * np.log1p(-p) - normalizer)
    over = rank[mode]["probability_conditional_size_above_limit"]
    density.plot(p, pdf, color=color, linewidth=2.4, label=f"{label} · {over:.1%} above 5%")
    density.fill_between(p, pdf, where=p >= 0.05, color=color, alpha=0.19)
density.axvline(0.05, color="#66728a", linestyle="--", linewidth=1)
density.set(title="A trained threshold has a distribution of sizes", xlabel="False-positive rate with the threshold held fixed",
            ylabel="Probability density", xlim=(0.005, 0.096), ylim=(0, None))
density.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
density.legend(loc="upper right", frameon=False, fontsize=9)

groups = data["all_cells_intersection_union"]
x = np.arange(len(groups))
for offset, rate, color in zip((-0.19, 0.19), (0.02, 0.03), colors):
    sizes = [next(row for row in group["required"] if row["true_rate"] == rate)["first_all_cells_lower_90"]
             for group in groups]
    bars = budget.bar(x + offset, sizes, width=0.34, color=color, label=f"True rate {rate:.0%} in each cell")
    labels = budget.bar_label(bars, fmt="%d", fontsize=9, padding=3)
    for label, bar in zip(labels, bars):
        if 450 <= bar.get_height() < 499:
            label.set_position((0, -13))
            label.set_color("white")
budget.axhline(499, color="#66728a", linestyle="--", linewidth=1, label="Proposed holdout · 499")
budget.set(title="Auditing all cells needs more realizations", ylabel="Independent realizations per cell",
           xticks=x, xticklabels=[f"{group['cells']} cells" if group["cells"] > 1 else "1 cell" for group in groups],
           ylim=(0, 2250))
budget.legend(loc="upper left", frameon=False, fontsize=9)
fig.savefig(HERE / "finite-holdout.png", dpi=160, facecolor="white", metadata={"Software": "Matplotlib"})
