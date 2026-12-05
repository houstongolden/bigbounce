"""Plot the extra radiation budget of the direct-mixing calculation."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
data = json.loads((HERE/"mixing-results.json").read_text())
central = data["central"]
rows = [r for r in central["charge_examples"] if r["electric_charge_over_e"]>0]
rows.append(central["diagnostic_threshold"])
rows.sort(key=lambda r:r["electric_charge_over_e"])
base = central["checks"]["no_mixing"]
charge = np.array([r["electric_charge_over_e"] for r in rows])
hidden = np.array([r["hidden_delta_N_eff"]-base["hidden_delta_N_eff"] for r in rows])
free = np.array([r["free_streaming_N_eff"]-base["free_streaming_N_eff"] for r in rows])

fig,ax = plt.subplots(figsize=(6.7,4),layout="constrained")
ax.loglog(charge,hidden+free,marker="o",color="#225876",lw=2,label="Total increase")
ax.loglog(charge,hidden,marker=".",color="#a44670",lw=1.5,label="Hidden fluid increase")
ax.loglog(charge,free,marker=".",color="#28746c",lw=1.5,label="Free-streaming increase")
remaining = central["diagnostic_threshold"]["excess_over_no_mixing"]
ax.axhline(remaining,color="#777c86",ls="--",lw=1.2,label="Diagnostic radiation budget")
ax.set(xlabel=r"Hidden fermion electric charge $|q_\chi|/e$",
       ylabel=r"Radiation increase $\delta N_{\rm eff}$",
       title="Post-decoupling heat exchange can raise both radiation components")
ax.grid(axis="y",alpha=.16)
ax.legend(loc="upper left",frameon=False,fontsize=8.5)
ax.spines[["right","top"]].set_visible(False)
fig.savefig(HERE/"millicharge-radiation.png",dpi=200,facecolor="white")
