"""Plot discrete cutoff changes from the archived three-way check."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

receipt, output = map(Path,sys.argv[1:])
data = json.loads(receipt.read_text())
records = data["forward"]
clocks = np.array([row["clock"] for row in records])
maximum = data["common_phase_peak"]
roots = [len(row["roots"]) for row in records]
max_curve = lambda row,phi: sum(coef*np.cos(phi)**(3-i)*np.sin(phi)**i for i,coef in enumerate(row["basis"]))
fig,(top,bottom)=plt.subplots(2,1,figsize=(7.9,6.6),layout="constrained")
blue,red,gray = "#315a91","#9a3b57","#4b5260"
top.scatter(clocks,[row["discriminant"] for row in records],c=[blue if n==3 else red for n in roots],s=57,zorder=3)
top.axhline(0,color=gray,linewidth=1)
for t,row,n in zip(clocks,records,roots):
    top.annotate(f"{n}",(t,row["discriminant"]),xytext=(8,0),textcoords="offset points",va="center",color=gray)
top.set(xlabel="Finite preparation clock",ylabel="Normalized discriminant",
        title="Zero-phase counts across finite incoming boundaries")
top.set_yscale("symlog", linthresh=.05)
top.set_ylim(-.07,8.)
top.set_yticks([-.03,0.,.03,.1,1.,5.], labels=["−0.03","0","0.03","0.1","1","5"])
top.invert_xaxis()
phases = np.linspace(0,np.pi,401)
selected = [records[0],records[-2],records[-1]]
for row,color,style in zip(selected,(gray,blue,red),("--","-","-")):
    bottom.plot(np.rad2deg(phases),max_curve(row,phases)/maximum,label=f"Start {row['clock']:.2f}",color=color,linestyle=style)
bottom.axhline(0,color=gray,linewidth=.8)
bottom.set(xlabel="Matched phase (degrees)",ylabel="Cubic coefficient / common peak",
           xlim=(0,180),title="Phase maps on a shared vertical scale")
bottom.legend(frameon=False,ncols=3,loc="best")
for ax in (top,bottom):
    ax.spines[["top","right"]].set_visible(False)
fig.savefig(output,dpi=180)
