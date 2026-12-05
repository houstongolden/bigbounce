"""Show the late-transport response relative to the same-state fluid control."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
data = json.loads((HERE/"kinetic-results.json").read_text())
rows = data["rows"]
q = np.array([row["q"] for row in rows])
baseline = np.array([row["modes"]["ideal"]["amplitudes"] for row in rows])
fig, (total, hidden) = plt.subplots(2,1,sharex=True,figsize=(8.2,6.3))
fig.subplots_adjust(left=.17,right=.95,top=.80,bottom=.13,hspace=.25)
fig.text(.17,.93,"Late transport in the two-bath model",fontsize=20,weight="bold",color="#172536")
fig.text(.17,.88,"Common initial perturbations · Compared with the ideal-fluid continuation",
         fontsize=10.5,color="#48586d")

for key,label,color in [
    ("hidden_kinetic","Hidden relaxation hierarchy","#176b6c"),
    ("hidden_kinetic_visible_viscosity","Hidden hierarchy + visible viscosity","#aa4b35"),
]:
    relative = np.array([row["modes"][key]["amplitudes"] for row in rows])/baseline
    total.semilogx(q,100*(relative[:,0]-1),"o-",color=color,ms=4,label=label)
    hidden.loglog(q,100*relative[:,2],"o-",color=color,ms=4)
total.axhline(0,ls="--",lw=1,color="#526677")
total.set_ylabel("Total amplitude change (%)")
total.legend(frameon=False,loc="lower left")
hidden.set_ylabel("Hidden amplitude retained (%)")
hidden.set_xlabel("Dimensionless wave number q")
hidden.set_xticks(q,["0.0003","0.00949","0.03"])
for ax in (total,hidden):
    ax.spines[["top","right"]].set_visible(False)
    ax.grid(axis="y",alpha=.16)
fig.savefig(HERE/"late-kinetic-response.png",dpi=190,facecolor="white")
