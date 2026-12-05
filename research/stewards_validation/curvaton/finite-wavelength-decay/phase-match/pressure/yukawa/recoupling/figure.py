"""Render the temperature and thermal-force histories for the sampled rates."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "results.json").read_text())
rows = data["trajectories"]
fig, (temp, force) = plt.subplots(2, 1, sharex=True, figsize=(8.2, 6.4))
fig.subplots_adjust(left=.16, right=.96, top=.79, bottom=.13, hspace=.22)
fig.text(.16,.93,"The fermion bath heats before it equilibrates",fontsize=18,weight="bold",color="#172536")
fig.text(.16,.88,"Initially cold bath · Each coupling fitted at the same final total density",
         fontsize=10.5,color="#48586d")

for key, color, label in [
    ("0.0","#737f8e","No exchange"),
    ("1.0","#176b6c","Exchange rate 1 · selected"),
    ("10.0","#aa4b35","Exchange rate 10"),
]:
    row = rows[key]
    temp.semilogy(row["N"],row["temperature_ratio"],color=color,label=label,lw=1.9)
    force.semilogy(row["N"],100*np.array(row["thermal_force_bound"]),color=color,lw=1.9)
selected = next(row for row in data["rows"] if row["exchange"] == data["selected_exchange"])
reference_n = selected["reference_decay"]["N"]
for ax in (temp,force):
    ax.grid(axis="y",alpha=.16)
    ax.spines[["right","top"]].set_visible(False)
    ax.axvline(reference_n,color="#93a0ae",lw=1,ls=":")
temp.axhline(1,color="#536879",ls="--",lw=1)
temp.set_ylabel(r"Temperature ratio $T_f/T_v$")
temp.legend(frameon=False,loc="upper left")
force.axhline(10,color="#536879",ls="--",lw=1)
force.text(.13,12,"10% force budget",fontsize=9.5,color="#48586d")
force.set_ylabel("Thermal force bound (%)")
force.set_xlabel(r"Expansion since onset $N=\ln(a/a_0)$")
force.text(reference_n-.12,4e-4,r"Reference $H=\Gamma$",ha="right",fontsize=9,color="#48586d")
fig.savefig(HERE/"recoupling.png",dpi=190,facecolor="white")
