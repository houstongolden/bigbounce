"""Plot the resolved contrast by region, showing conditional draw error."""
import json
from pathlib import Path
import sys

import matplotlib.pyplot as plt

data = json.loads(Path(sys.argv[1]).read_text())
fig, panels = plt.subplots(2, 2, figsize=(8.6,5.8), sharex=True, sharey=True, layout="constrained")
fig.suptitle("How redshift selection changes DESI mock cross-power",fontsize=15)
styles = [("#187d86","Observed curve minus mock curve"),("#a45230","Observed counts minus FKP-adjusted curve")]
for ax,(region,row) in zip(panels.flat,data["regions"].items(),strict=True):
    cap,side=region.split("_")
    ax.set_title(f"{'North' if cap=='NGC' else 'South'} · {side} Galactic latitude",loc="left")
    for pair,(color,label) in zip(row["pairs"].values(),styles,strict=True):
        mean,se=pair["mean"],pair["se"]
        ax.plot(row["k"],mean,color=color,marker="o",markersize=3,linewidth=1.6,label=label)
        ax.fill_between(row["k"],[a-b for a,b in zip(mean,se)],[a+b for a,b in zip(mean,se)],color=color,alpha=.15)
    ax.axhline(0,color="#9a99a2",linewidth=.7)
    ax.spines[["top","right"]].set_visible(False)
panels[0,0].legend(frameon=False,fontsize=7.8)
fig.supxlabel(r"Wavenumber $k$ ($h\,\mathrm{Mpc}^{-1}$)")
fig.supylabel("Mean paired shift (% of regional baseline peak)")
fig.savefig(sys.argv[2],dpi=220)
