"""Render the sampled acoustic norm and its endpoint interpolation error."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
data = json.loads((HERE/"results.json").read_text())
rows = data["samples"]
q = np.asarray([p["q"] for p in rows])
amplitude = np.asarray([p["envelope"] for p in rows])
ratio = 10**np.asarray([p["log10_ratio_to_chord"] for p in rows])
extreme = data["largest_residual_index"]

plt.rcParams.update({
    "font.family":"DejaVu Sans","font.size":12,"axes.spines.top":False,
    "axes.spines.right":False,"axes.labelcolor":"#233043","text.color":"#172536",
    "axes.edgecolor":"#aab5c4","xtick.color":"#47566b","ytick.color":"#47566b",
})
fig, (top,bottom) = plt.subplots(2,1,sharex=True,figsize=(9.2,6.2),
                                 gridspec_kw={"height_ratios":[2,1]})
fig.subplots_adjust(left=.14,right=.96,top=.79,bottom=.14,hspace=.13)
fig.text(.14,.93,"Curvaton acoustic transfer across the band",weight="bold",fontsize=20)
fig.text(.14,.88,"Conditional decay model · Radiation amplitude after decay",fontsize=11,color="#47566b")

top.loglog(q,amplitude/ratio,"--",color="#778599",label="Power law through both endpoints")
top.loglog(q,amplitude,"o-",color="#176b6c",ms=4,label="Coupled pressure and decay")
top.scatter(q[extreme],amplitude[extreme],color="#aa4b35",s=47,zorder=4)
top.set_ylabel("Acoustic norm E")
top.legend(loc="best",frameon=False)
bottom.axhline(1,color="#778599",lw=1,ls="--")
bottom.semilogx(q,ratio,"o-",color="#176b6c",ms=4)
bottom.scatter(q[extreme],ratio[extreme],color="#aa4b35",s=47,zorder=4)
bottom.set_ylabel("E / endpoint fit")
bottom.set_xlabel("Dimensionless wave number q")
fig.savefig(HERE/"acoustic-band.png",dpi=200,facecolor="white")
