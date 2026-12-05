"""Plot stochastic versus coherent amplitudes and the source decomposition."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
receipt = json.loads((HERE/"noise-results.json").read_text())
plasma = json.loads((HERE/"plasma-results.json").read_text())
rows = receipt["rows"]
x = np.arange(len(rows))
labels = ["0.0003","0.00949","0.03"]

fig,(modes,sources) = plt.subplots(2,1,sharex=True,figsize=(8.2,6.5))
fig.subplots_adjust(left=.17,right=.95,top=.79,bottom=.17,hspace=.23)
fig.text(.17,.92,"Thermal fluctuations in two radiation baths",fontsize=19,weight="bold",color="#172536")
fig.text(.17,.865,"Late noise generated from zero initial covariance",
         fontsize=10.5,color="#48586d")

modes.semilogy(x,[r["visible_rms"] for r in rows],"o-",ms=5,color="#aa4b35",label="Coupled visible noise")
modes.semilogy(x,plasma["phase_averaged_deterministic_visible_X_rms"],"s--",ms=4,
               color="#176b6c",label="Coherent visible transfer")
modes.set_ylabel(r"Visible density rms in $X$")
modes.legend(frameon=False,loc="lower left")
fractions = np.array([[v[0][0]/r["variance_from_zero"][0][0] for v in r["source_covariances"]]
                      for r in rows])
height = np.zeros(len(rows))
for i,(label,color) in enumerate([
    ("Visible internal","#176b6c"),("Hidden internal and reseeding","#7e94a9"),("Reciprocal exchange","#aa4b35")
]):
    values = 100*fractions[:,i]
    sources.bar(x,values,bottom=height,width=.45,color=color,label=label)
    height += values
sources.set_ylabel("Visible noise variance (%)")
sources.set_xticks(x,labels)
sources.set_xlabel("Dimensionless wave number q")
sources.legend(frameon=False,loc="upper center",bbox_to_anchor=(.5,-.27),ncols=3,fontsize=8)
for ax in (modes,sources):
    ax.spines[["top","right"]].set_visible(False)
    ax.grid(axis="y",alpha=.15)
    ax.set_axisbelow(True)
fig.savefig(HERE/"coupled-thermal-noise.png",dpi=190,facecolor="white")
