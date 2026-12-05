"""Plot the preregistered synthetic covariance-reuse comparison."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

here = Path(__file__).resolve().parent
results = json.loads((here / "results.json").read_text())
cases = results["cases"]
labels = ["12\nGaussian", "12\nVar. scale t₅", "48\nGaussian", "48\nVar. scale t₅"]
colors = {"split": "#566178", "naive": "#c25035", "symmetric": "#176e67"}
names = {"split": "Split fit", "naive": "Naive reuse", "symmetric": "Symmetric reuse"}

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.labelcolor": "#262b34", "text.color": "#262b34"})
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharex=True)
x = np.arange(len(cases))
for axis, result_idx, methods, title, limits in (
    (axes[0], 0, ("split", "naive", "symmetric"), "False positives under the null", (0, .37)),
    (axes[1], 2, ("split", "symmetric"), "Power at a 2.5σ synthetic shift", (0, .72)),
):
    width = .23 if len(methods) == 3 else .30
    for i, method in enumerate(methods):
        estimates = [case["results"][result_idx]["methods"][method] for case in cases]
        rates = [item["fraction"] for item in estimates]
        errors = [[item["fraction"] - item["wilson95"][0] for item in estimates],
                  [item["wilson95"][1] - item["fraction"] for item in estimates]]
        axis.bar(x + (i - (len(methods) - 1) / 2) * width, rates, width=width * .9,
                 label=names[method], color=colors[method], yerr=errors, capsize=2,
                 error_kw={"linewidth": .8, "ecolor": "#20242a"})
    axis.set_title(title, fontweight="bold", loc="left", pad=12)
    axis.set_ylim(*limits)
    axis.set_xticks(x, labels)
    axis.set_xlabel("Nuisance dimensions and noise model")
    axis.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    axis.grid(axis="y", color="#e0e4e9", linewidth=.7)
    axis.set_axisbelow(True)
axes[0].axhline(.05, color="#303846", linestyle="--", linewidth=1)
axes[0].set_ylabel("Rejection rate")
handles, legend_labels = axes[0].get_legend_handles_labels()
fig.legend(handles, legend_labels, loc="upper center", bbox_to_anchor=(.5, .90), ncol=3, frameon=False)
fig.suptitle("Symmetric mock reuse preserves calibration in a synthetic test", y=.98, fontweight="bold", fontsize=16)
fig.text(.5, .033, "6,000 trials per case · 95% Wilson intervals · no observed DESI outcomes", ha="center", fontsize=9)
fig.subplots_adjust(left=.09, right=.98, top=.74, bottom=.22, wspace=.27)
fig.savefig(here / "rank-reuse.png", dpi=180)
