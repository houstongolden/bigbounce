"""Show why the fluid and perfect-fluid requirements differ."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
data = json.loads((HERE/"results.json").read_text())
rows = data["gauge_diagnostics"]
q = np.array([row["q"] for row in rows])
local = [row["eta_over_s_limit_for_local_gate_both_baths"][1] for row in rows]
attenuation = [row["eta_over_s_limit_for_ten_percent_isolated_late_attenuation"][1] for row in rows]
viscosity = next(item["eta_over_s"] for item in rows[0]["u1_hidden_scan"]
                 if item["gauge_coupling"] == data["hidden_reference_charge"])

fig, ax = plt.subplots(figsize=(8.1,5.0))
fig.subplots_adjust(left=.16,right=.95,top=.78,bottom=.14)
fig.text(.16,.91,"Fluid validity and acoustic damping",fontsize=20,weight="bold",color="#172536")
fig.text(.16,.85,"Hidden bath · viscosity ceilings on the refitted background",
         fontsize=10.5,color="#48586d")
ax.loglog(q,local,"o-",color="#176b6c",label="Local fluid criterion through decay",lw=1.7,ms=4)
ax.loglog(q,attenuation,"s-",color="#aa4b35",label="Less than 10% isolated late sound loss",lw=1.7,ms=4)
ax.axhline(viscosity,ls="--",color="#526677",lw=1.2,label="U(1) example at e = 0.303")
ax.set_ylabel(r"Shear viscosity over entropy $\eta/s$")
ax.set_xlabel("Dimensionless wave number q")
ax.set_xticks(q,["0.0003","0.00949","0.03"])
ax.spines[["top","right"]].set_visible(False)
ax.grid(axis="y",alpha=.16)
ax.legend(frameon=False,loc="lower left")
fig.savefig(HERE/"viscosity-budgets.png",dpi=190,facecolor="white")
