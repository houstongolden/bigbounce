"""Compare decay shot diagnostics with coherent modes."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
data = json.loads((HERE/"active-noise-results.json").read_text())
reference = json.loads((HERE/"plasma-results.json").read_text())
rows = data["rows"]
q = np.array([row["q"] for row in rows])
fig,(amplitude,share) = plt.subplots(2,1,sharex=True,figsize=(8,6.3))
fig.subplots_adjust(left=.18,right=.95,top=.79,bottom=.14,hspace=.24)
fig.text(.18,.92,"Thermal and decay noise during conversion",fontsize=18,weight="bold",color="#172536")
fig.text(.18,.87,"Two radiation baths and reciprocal discrete energy transfer",fontsize=10.5,color="#48586d")
amplitude.loglog(q,reference["phase_averaged_deterministic_visible_X_rms"],"s--",color="#176b6c",
                 label="Coherent visible transfer",ms=4)
amplitude.loglog(q,[row["central"]["gross_count"]["visible_rms"] for row in rows],"o-",color="#aa4b35",
                 label="Visible noise with gross decay counts",ms=4)
amplitude.set_ylabel(r"Visible density rms in $X$")
amplitude.legend(frameon=False,loc="lower left")
share.loglog(q,[100*row["central"]["gross_poisson_share_of_visible_variance"] for row in rows],
             "o-",color="#aa4b35",ms=4)
share.set_ylabel("Decay share of noise variance (%)")
share.set_xlabel("Dimensionless wave number q")
share.set_xticks(q,["0.0003","0.00949","0.03"])
for ax in (amplitude,share):
    ax.spines[["top","right"]].set_visible(False)
    ax.grid(axis="y",alpha=.15)
fig.savefig(HERE/"active-decay-noise.png",dpi=190,facecolor="white")
