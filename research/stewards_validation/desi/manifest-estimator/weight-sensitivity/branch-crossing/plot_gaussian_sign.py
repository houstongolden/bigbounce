"""Plot recovered signs on the existing matched-noise draws."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent
doc = json.loads((HERE / "gaussian-sign-results.json").read_text())
n = doc["noise_draws_shared_across_cases"]
methods = [
    ("nonlinear", "Nonlinear fit", "#455d79"),
    ("projected", "Projected score", "#287971"),
    ("oracle", "Known-mean benchmark", "#ad593c"),
]
fig, ax = plt.subplots(figsize=(10, 5.3))
fig.subplots_adjust(left=.28, right=.93, top=.77, bottom=.17)
fig.text(.075, .93, "How well does the DESI development model recover the sign?",
         fontsize=17, weight="bold", color="#172a3e")
fig.text(.075, .857, "Released mock-1 windows · Fixed synthetic Gaussian covariance · 192 shared noise draws",
         fontsize=10.5, color="#43546a")
for offset, injected in ((0, "-40"), (4, "40")):
    for i, (method, _, color) in enumerate(methods):
        observed = doc["case_decisions"][injected][method]["correct"]
        ax.barh(offset + i, observed / n, color=color, height=.61)
        ax.text(observed / n + .021, offset + i, f"{observed}/{n}", va="center", fontsize=10.5, color="#172a3e")
ax.set_yticks([0, 1, 2, 4, 5, 6], [
    *[label for _, label, _ in methods], *[label for _, label, _ in methods],
])
ax.set_ylim(6.55, -.55)
for y, injection in ((1, "−40"), (5, "+40")):
    center = fig.transFigure.inverted().transform(ax.transData.transform((0, y)))[1]
    fig.text(.075, center, injection, fontsize=12, weight="bold", va="center", color="#172a3e")
ax.set_xlim(0, 1.03)
ax.set_xticks([0, .25, .50, .75, 1])
ax.xaxis.set_major_formatter(PercentFormatter(1))
ax.tick_params(axis="both", length=0, pad=8, labelcolor="#43546a")
ax.spines[:].set_visible(False)
ax.set_xlabel("Correct signs across all 192 trials at each injected contrast", labelpad=11, color="#43546a")
fig.text(.075, .033, "Failed nonlinear fits count as no decision. The known-mean benchmark uses the exact simulated means.",
         fontsize=9, color="#43546a")
fig.savefig(HERE / "gaussian-sign.png", dpi=180, facecolor="white")
