"""Plot the 240-bank synthetic stress case with pointwise Wilson intervals."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).parent
data = json.loads((root/"simulation.json").read_text())
rows = [row for row in data["cells"] if row["n_banks"] == 240]
labels = ["Gaussian", "Shared $t_5$", "Shared outliers", "Heavier challenger"]
positions = np.arange(len(labels))
colors = ("#315a7d","#277d69")
methods = ("pitman_morgan","difference_sign_flip")
method_labels = ("Pitman–Morgan", "Paired sign flip")

plt.rcParams.update({"font.size":10, "axes.spines.top":False, "axes.spines.right":False,
                     "text.color":"#182f43", "axes.labelcolor":"#182f43"})
fig, panels = plt.subplots(1, 2, figsize=(10, 4.65), layout="constrained")
fig.suptitle("Paired variance tests with 240 banks",
             fontweight="bold", fontsize=17, x=.015, ha="left")
for axis, mode, ylabel in zip(panels, ("boundary null rejection","power"),
                             ("False positives (%)","Power (%)")):
    subset = [r for r in rows if r["estimand"]==mode]
    for i, (method, color, label) in enumerate(zip(methods, colors, method_labels)):
        values = np.array([r[method]["rate"]*100 for r in subset])
        interval = np.array([r[method]["pointwise_95_percent_wilson_interval"]
                             for r in subset])*100
        axis.bar(positions+(i-.5)*.34, values, width=.32, color=color, label=label,
                 yerr=np.array([values-interval[:,0],interval[:,1]-values]),
                 capsize=2, error_kw={"elinewidth":.8,"capthick":.8})
    axis.set(xticks=positions, xticklabels=labels, ylabel=ylabel)
    axis.tick_params(axis="x", rotation=15)
    axis.set_title("Equal variances" if mode=="boundary null rejection" else "SD ratio = 0.894",
                   loc="left", pad=10, fontweight="bold")
    if mode=="boundary null rejection":
        axis.axhline(5, color="#9c5a37", linestyle="--", linewidth=1)
        axis.set_ylim(0, 16)
    else:
        axis.set_ylim(0, 108)
handles, labels = panels[0].get_legend_handles_labels()
fig.legend(handles, labels, ncol=2, loc="outside lower center",
           frameon=False, fontsize=10)
fig.savefig(root/"test-calibration.png", dpi=180, facecolor="white")
