"""Compare the interaction before and after balancing the weighted radial draws."""
import json
from pathlib import Path

import matplotlib.pyplot as plt

balanced = json.loads(Path("summary.json").read_text())
iid = json.loads(Path("previous-summary.json").read_text())
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,
                     "axes.labelcolor":"#233249","xtick.color":"#45536a","ytick.color":"#45536a"})
fig, axes = plt.subplots(2, 2, figsize=(10.5, 6.7), sharex=True)
fig.set_facecolor("#f6f8fb")
for ax, name in zip(axes.flat, ("NGC_low","NGC_high","SGC_low","SGC_high"), strict=True):
    previous = iid["regions"][name]["shells"]
    weighted = balanced["regions"][name]["shells"]
    waves = [row["k"] for row in weighted]
    ax.plot(waves, [row["difference"] for row in previous], color="#707c91",
            linestyle="--", linewidth=2.25, label="Independent redshift draws")
    ax.errorbar(waves, [row["difference"] for row in weighted], yerr=[row["sem"] for row in weighted],
                color="#0c7781", linewidth=1.45, marker="o", markersize=3.2, capsize=2,
                label="Balanced weighted draws")
    cap, side = name.split("_")
    ax.set_title(f"{cap} / {side} Galactic latitude", loc="left", weight="bold", color="#182e49")
    ax.axhline(0, color="#b1bdcc", lw=1, zorder=0)
    ax.grid(axis="y", alpha=.15)
    ax.spines[["top","right","left","bottom"]].set_visible(False)
    ax.tick_params(length=0, pad=5)
fig.text(.083,.943,"DESI cross-power interaction after balancing redshift draws",
         fontsize=18,weight="bold",color="#162940")
ratio = balanced["primary"]["tv_reduction_factor"]
fig.text(.083,.900,f"The largest cap-wide histogram mismatch fell by {ratio:.0f}×.",
         fontsize=11,color="#45536a")
items, titles = axes[0,0].get_legend_handles_labels()
fig.legend(items,titles,loc="upper left",bbox_to_anchor=(.072,.877),ncol=2,frameon=False)
fig.supxlabel(r"Wave number $k$ [$h\,\mathrm{Mpc}^{-1}$]",x=.52,y=.083,fontsize=11,color="#233249")
fig.supylabel("Interaction in percentage points of the native regional peak",x=.023,
              fontsize=10.5,color="#233249")
fig.text(.083,.035,"Public DESI mock1. Error bars summarize eight paired draws within each design.",
         fontsize=9,color="#45536a")
fig.subplots_adjust(left=.105,bottom=.15,right=.963,top=.79,hspace=.36,wspace=.23)
fig.savefig("balanced-radial.png",dpi=190,facecolor=fig.get_facecolor())
