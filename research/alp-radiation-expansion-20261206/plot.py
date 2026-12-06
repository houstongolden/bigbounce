"""Plot paired rotation shifts for the 59 earlier history-and-band matches."""
import csv

import matplotlib.pyplot as plt
import numpy as np

with open("paired-rotations.csv",newline="") as handle:
    rows=list(csv.DictReader(handle))
initial=np.array([float(row["beta_no_radiation_deg"]) for row in rows])
radiation=np.array([float(row["beta_radiation_deg"]) for row in rows])
matched=np.array([float(row["beta_radiation_matched_h0_deg"]) for row in rows])
lost=np.array([row["radiation_passes_history_and_band"]=="False" for row in rows])
assert len(initial)==59 and lost.sum()==1

fig,ax=plt.subplots(figsize=(8.6,5.05),facecolor="#f8fafc")
ax.set_facecolor(fig.get_facecolor())
ax.scatter(initial,1e6*(radiation-initial),s=25,c="#235d84",alpha=.8,label="Radiation added")
ax.scatter(initial,1e6*(matched-initial),s=25,c="#a45a33",alpha=.85,marker="x",label="Radiation added, matched H₀")
ax.scatter(initial[lost],1e6*(radiation[lost]-initial[lost]),s=82,facecolor="none",
           edgecolor="#ae3b34",linewidth=1.5,label="Fails the 1% energy cut")
ax.axhline(0,color="#82919d",linewidth=1)
ax.set_xlabel("Rotation before adding radiation (degrees)")
ax.set_ylabel("Rotation shift (microdegrees)")
ax.spines[["top","right"]].set_visible(False)
ax.grid(axis="y",alpha=.16)
ax.legend(frameon=False,loc="upper right",fontsize=8.5)
fig.text(.11,.93,"58 of 59 ALP matches survive radiation",fontsize=18,weight="bold",color="#183552")
fig.text(.11,.86,"All 59 remain in the rotation band. One exceeds the full-history energy cut.",
         fontsize=10,color="#304759")
fig.subplots_adjust(left=.11,right=.965,top=.78,bottom=.16)
fig.savefig("radiation-shifts.png",dpi=170,facecolor=fig.get_facecolor())
