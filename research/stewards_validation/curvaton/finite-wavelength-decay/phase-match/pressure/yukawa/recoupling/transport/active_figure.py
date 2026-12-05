"""Compare the final mode shapes after kinetic evolution through decay."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
data = json.loads((HERE/"active-results.json").read_text())
rows = data["rows"]
q = np.array([row["q"] for row in rows])
logq = np.log10(q)
base = np.array([row["modes"]["ideal"]["amplitudes"][0] for row in rows])
fig, (shape,amp) = plt.subplots(2,1,sharex=True,figsize=(8.4,6.3))
fig.subplots_adjust(left=.17,right=.95,top=.78,bottom=.13,hspace=.26)
fig.text(.17,.92,"Acoustic transfer through active decay",fontsize=20,weight="bold",color="#172536")
fig.text(.17,.865,"Kinetic evolution begins before 99.99% of the modeled radiation production",
         fontsize=10.5,color="#48586d")

for key,label,color,ls in [
    ("ideal","Ideal two-bath reference","#737f8e","--"),
    ("hidden_kinetic","Hidden kinetic relaxation","#176b6c","-"),
    ("hidden_kinetic_visible_viscosity","Also visible shear viscosity","#aa4b35","-"),
]:
    values = np.array([row["modes"][key]["amplitudes"][0] for row in rows])
    loga = np.log10(values)
    chord = np.interp(logq,logq[[0,-1]],loga[[0,-1]])
    shape.semilogx(q,100*(10**(loga-chord)-1),marker="o",ls=ls,color=color,label=label,ms=4)
    amp.semilogx(q,100*(values/base-1),marker="o",ls=ls,color=color,ms=4)
for ax in (shape,amp):
    ax.spines[["top","right"]].set_visible(False)
    ax.grid(axis="y",alpha=.16)
shape.set_ylabel("Above endpoint fit (%)")
shape.legend(frameon=False,loc="best")
amp.set_ylabel("Amplitude vs ideal (%)")
amp.set_xlabel("Dimensionless wave number q")
amp.set_xticks(q,["0.0003","0.00949","0.03"])
fig.savefig(HERE/"active-kinetic-response.png",dpi=190,facecolor="white")
