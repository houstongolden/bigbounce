"""Plot the mixed-arm cross-power decomposition for all four sky regions."""
import json
from pathlib import Path

import matplotlib.pyplot as plt

data = json.loads(Path("summary.json").read_text())
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,
                     "axes.labelcolor":"#233249","xtick.color":"#45536a","ytick.color":"#45536a"})
fig, axes = plt.subplots(2, 2, figsize=(10.4,6.8),sharex=True)
fig.set_facecolor("#f6f8fb")
for ax, (name, region) in zip(axes.flat, data["regions"].items(), strict=True):
    rows = region["shells"]
    k = [row["k"] for row in rows]
    for key, label, color, style in (
        ("total","Both toggles","#152c4f","-"),
        ("lrg","LRG alone","#087e87","--"),
        ("qso","QSO alone","#9e571b","-"),
        ("joint","Mixed interaction","#a04369",":"),
    ):
        ax.plot(k,[row[key]["mean"] for row in rows],label=label,color=color,ls=style,lw=1.9)
    cap, side = name.split("_")
    ax.set_title(f"{cap} / {side} Galactic latitude",loc="left",weight="bold",color="#182e49")
    ax.axhline(0,color="#aebacc",lw=1,zorder=0)
    ax.grid(axis="y",alpha=.16)
    ax.spines[["top","right","left","bottom"]].set_visible(False)
    ax.tick_params(length=0,pad=5)
fig.text(.084,.945,"Which tracer drives the DESI cross-power response?",
         fontsize=19,weight="bold",color="#162940")
fig.text(.084,.904,"Toggle sky-dependent redshift assignment separately for QSO and LRG.",
         fontsize=11,color="#45536a")
handles, labels = axes[0,0].get_legend_handles_labels()
fig.legend(handles,labels,loc="upper left",bbox_to_anchor=(.074,.88),ncol=4,frameon=False)
fig.supxlabel(r"Wave number $k$ [$h\,\mathrm{Mpc}^{-1}$]",x=.52,y=.082,fontsize=11,color="#233249")
fig.supylabel("Percentage points of the native regional peak",x=.022,fontsize=10.5,color="#233249")
fig.text(.084,.035,"Public DESI mock1. Curves show means over eight paired draws.",
         fontsize=9,color="#45536a")
fig.subplots_adjust(left=.108,bottom=.15,right=.962,top=.79,hspace=.38,wspace=.23)
fig.savefig("tracer-attribution.png",dpi=190,facecolor=fig.get_facecolor())
