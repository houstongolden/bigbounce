"""Show size and power of both repeat-paint tests under four latent laws."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

root = Path(__file__).resolve().parent
result = json.loads((root / "result.json").read_text())
cases = result["primary"]["cases"]
labels = ["Gaussian", "Student t₅", "Shared high-variance draws", "Skewed dependence"]
styles = [("gaussian_t", "#1d6181", "Gaussian correlation test"),
          ("studentized_product", "#a84422", "Studentized covariance")]
fig, panels = plt.subplots(1, 2, figsize=(12.4, 4.8), layout="constrained")
fig.suptitle("The DESI repeat-paint test is sensitive to the shape of the errors",
             x=.045, ha="left", fontsize=18)
for ax, ratio, title, limit, threshold in (
    (panels[0], 1.05, "False approval at the 1.05 ceiling", .325, .05),
    (panels[1], .96006, "Power at the pilot alternative", 1.03, None),
):
    rows = [row for row in cases if row["repeat_banks"] == 615 and row["sd_ratio"] == ratio]
    y = np.arange(len(labels))
    for i, (method, color, label) in enumerate(styles):
        rates = [row[method]["rate"] for row in rows]
        bounds = np.array([row[method]["wilson_95"] for row in rows])
        errors = np.vstack((rates - bounds[:,0], bounds[:,1] - rates))
        ax.barh(y + (-.17 if i == 0 else .17), rates, .31, label=label,
                color=color, xerr=errors, error_kw={"linewidth": .8, "ecolor": "#313131"})
    if threshold is not None:
        ax.axvline(threshold, ls="--", lw=1, color="#1d1d1d")
    ax.set(title=title, xlim=(0,limit), yticks=y, yticklabels=labels)
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.spines[["top","right"]].set_visible(False)
    ax.invert_yaxis()
panels[1].tick_params(axis="y", labelleft=False)
panels[0].legend(loc="lower center", bbox_to_anchor=(.76, -.28), ncol=2, frameon=False)
fig.savefig(root / "test-size-and-power.png", dpi=160)
