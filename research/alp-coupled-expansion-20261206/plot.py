"""Render paired rotation shifts and export the plotted values."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from run import ALP

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("fixed",type=Path)
parser.add_argument("coupled",type=Path)
args=parser.parse_args()
with np.load(args.fixed) as fixed, np.load(args.coupled) as coupled:
    idx=coupled["matched_indices"]
    factors=np.degrees(ALP.ALPHA_EM*fixed["coupling"][idx]/(4*np.pi))
    old=factors*fixed["trajectory"][idx,0]
    main=factors*coupled["coupled"][idx,0]
    matched=factors*coupled["matched"][:,0]
    rows=zip(idx, old, main, matched, coupled["coupled"][idx,-1], coupled["matched_vacuum"])
    with open("paired-survivors.csv","w",newline="") as handle:
        writer=csv.writer(handle,lineterminator=chr(10))
        writer.writerow(("draw_index_zero_based","beta_fixed_deg","beta_coupled_fixed_vacuum_deg",
                         "beta_coupled_matched_h0_deg","coupled_h0_over_reference","matched_vacuum_density"))
        writer.writerows(rows)

fig,ax=plt.subplots(figsize=(8.7,5.2),facecolor="#f8fafc")
ax.set_facecolor(fig.get_facecolor())
ax.scatter(old,1e3*(main-old),s=27,marker="o",alpha=.78,color="#205d83",label="Fixed dust and vacuum")
ax.scatter(old,1e3*(matched-old),s=25,marker="x",alpha=.75,color="#a64b26",label="Matched present Hubble rate")
ax.axhline(0,color="#8796a6",linewidth=1.2)
ax.axvline(.220,color="#a9b3bb",linestyle="--",linewidth=1)
ax.axvline(.334,color="#a9b3bb",linestyle="--",linewidth=1)
ax.set_xlim(.214,.340)
ax.set_xlabel("Fixed-background rotation (degrees)")
ax.set_ylabel("Change after coupling expansion (millidegrees)")
ax.spines[["right","top"]].set_visible(False)
ax.grid(axis="y",alpha=.17)
ax.legend(frameon=False,loc="lower right")
fig.text(.10,.93,"All 58 original ALP matches survive",fontsize=18,weight="bold",color="#17304a")
fig.text(.10,.865,"Paired shifts for draws that matched the ACT–Planck band below 1% throughout.",
         fontsize=10,color="#304759")
fig.text(.10,.035,"Dashed lines mark the boundaries of the signed ACT–Planck rotation band.",
         fontsize=9,color="#304759")
fig.subplots_adjust(left=.10,right=.97,top=.80,bottom=.19)
fig.savefig("coupled-shifts.png",dpi=170,facecolor=fig.get_facecolor())
