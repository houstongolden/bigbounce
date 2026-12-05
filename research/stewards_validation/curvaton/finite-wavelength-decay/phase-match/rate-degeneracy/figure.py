"""Render comparison from the measured committed outputs."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here=Path(__file__).resolve().parent
values=json.loads((here/"results.json").read_text())
calibration=json.loads((here.parents[2]/"phase-response/calibration.json").read_text())
matched,same=values["rows"]
models=["Same-rate dust","Rate-matched dust","Resolved field"]
colors=["#90611b","#186894","#323641"]
fig,axes=plt.subplots(2,1,figsize=(6.8,5.3))
fig.subplots_adjust(left=.26,right=.88,top=.90,bottom=.13,hspace=.83)
panels=[
    ("A   Superhorizon conversion",[same["zero_mode"],matched["zero_mode"],calibration["resolved"]["N1"]],"Curvature derivative per unit plateau perturbation",32),
    ("B   Outgoing radiation at matched wavelength",
     [same["fixed_physical_k"]["envelope"],matched["fixed_physical_k"]["envelope"],values["resolved_envelope"]],
     "Acoustic envelope per unit plateau perturbation",.31)]
for ax,(title,y,label,limit) in zip(axes,panels):
    ax.set_title(title,loc="left",fontweight="bold",fontsize=13,pad=10)
    ax.barh(range(3),y,color=colors,height=.53)
    ax.set_yticks(range(3),models)
    ax.invert_yaxis()
    ax.set_xlim(0,limit)
    for i,v in enumerate(y):
        ax.text(v+limit*.015,i,format(v,".3f" if limit>1 else ".5f"),va="center",fontsize=11)
    ax.set_xlabel(label)
    ax.spines[["right","left","top"]].set_visible(False)
    ax.tick_params(axis="y",length=0)
fig.text(.26,.018,"Present wavelength labeled by free-wave frequency 7.730 kHz.",fontsize=9)
fig.savefig(here/"transfer-comparison.png",dpi=200)
