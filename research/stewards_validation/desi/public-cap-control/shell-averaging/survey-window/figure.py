import json
from pathlib import Path
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent
rows=json.loads((root/"measured.json").read_text())["high_minus_low"]
fig,ax=plt.subplots(figsize=(7.5,3.5),layout="constrained")
for y,(row,color) in enumerate(zip(rows,("#176b69","#584b84"))):
    a,b=row["centered"],row["averaged"]
    ax.plot([a,b],[y,y],color=color,lw=2)
    ax.scatter([a],[y],s=65,facecolors="white",edgecolors=color,zorder=3)
    ax.scatter([b],[y],s=65,color=color,zorder=3)
    ax.annotate(f"{a:.2f}",(a,y),xytext=(0,-21),textcoords="offset points",ha="center")
    ax.annotate(f"{b:.2f}",(b,y),xytext=(0,10),textcoords="offset points",ha="center")
ax.set(yticks=[0,1],yticklabels=["All nine bins","Lowest bin removed"],xlim=(0,78),ylim=(-.5,1.5),
       xlabel="Fitted high-latitude minus low-latitude $f_{\\rm NL}$",
       title="Changing only the output-shell average in DESI development mock 1")
ax.plot([],[],marker="o",markerfacecolor="white",color="#42464b",ls="",label="Theory at mean wave number")
ax.plot([],[],marker="o",color="#42464b",ls="",label="Theory averaged over Fourier modes")
ax.legend(loc="upper left",frameon=False,fontsize=8)
ax.spines[["top","right","left"]].set_visible(False)
ax.tick_params(axis="y",length=0)
fig.savefig(root/"measured-contrast.png",dpi=170)
