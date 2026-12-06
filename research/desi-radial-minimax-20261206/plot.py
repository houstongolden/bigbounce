"""Plot the frozen selection and the fresh paired comparison."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

s, b = [json.loads(Path(path).read_text()) for path in sys.argv[1:3]]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                     "text.color": "#172b3b", "axes.labelcolor": "#172b3b"})
fig, (top, bottom) = plt.subplots(2, 1, figsize=(10, 7), layout="constrained")
fig.suptitle("A 39/25 draw split lowers estimated error on one DESI mock", x=.04, ha="left", fontsize=17, fontweight="bold")
pilot = np.array(list(s["pilot_predictions"].values()))
nums = np.array(list(s["pilot_predictions"]), dtype=int)
selected = s["pilot_choice"][0]
top.plot(nums, pilot.max(axis=1), color="#315781", lw=2.3, label="Worst shell")
top.plot(nums, pilot[:,0], color="#597d65", lw=1.8, ls="--", label="First shell")
top.scatter(selected, pilot[selected-32].max(), color="#a5522e", zorder=3)
top.annotate("39 QSO / 25 LRG", (selected,pilot[selected-32].max()),
             xytext=(5,14), textcoords="offset points", color="#913b1b")
top.set(xlabel="QSO draws out of 64", ylabel="Predicted SE ratio", title="Allocation selected on the earlier draw bank")
top.legend(frameon=False, loc="upper left")
k = np.array(s["k_h_mpc"])
lo,_,hi = b["fixed_prefix_strata"]["per_shell_quantiles"]
bottom.fill_between(k,lo,hi,color="#bad0dc",alpha=.65,label="5th–95th resampling percentiles")
bottom.plot(k,s["fresh_se_ratios"],color="#315781",lw=2.3,marker="o",ms=4.5,label="Fresh conditional estimate")
bottom.axhline(1,color="#63727c",lw=1.1,ls="--",label="32 QSO / 32 LRG reference")
bottom.set(xlabel=r"Shell center $k$ [$h$ Mpc$^{-1}$]", ylabel="Fresh SE ratio",
           title="Same public sky, disjoint fresh radial seeds")
bottom.legend(frameon=False, loc="best")
for ax in (top,bottom):
    ax.spines[["top","right"]].set_visible(False)
    ax.spines[["bottom","left"]].set_color("#b7c1c5")
    ax.title.set_ha("left")
    ax.title.set_position((0,1))
fig.savefig(sys.argv[3],dpi=180,facecolor="white")
