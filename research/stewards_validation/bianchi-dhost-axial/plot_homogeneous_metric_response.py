"""Render the forced homogeneous geometry for the largest sampled axial mode."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parent
data = json.loads((root/"homogeneous-metric-response.json").read_text())
record=data["cases"][-1]
track=np.array(record["track"])
fig,(metric,lapse)=plt.subplots(2,1,figsize=(7.7,5.6),sharex=True,layout="constrained")
fig.suptitle("Homogeneous response to an axial standing tensor wave",weight="bold",fontsize=15)
metric.plot(track[:,0],1e9*track[:,1],color="#285e8b",label=r"Log volume $w$")
metric.plot(track[:,0],1e9*track[:,2],color="#a44d31",label=r"Log scale ratio $\eta-\zeta$")
metric.set_ylabel(r"Metric response $\times10^9$")
metric.legend(frameon=False,loc="upper center",ncol=2)
lapse.plot(track[:,0],1e4*track[:,3],color="#548361")
lapse.set_ylabel(r"Homogeneous lapse $\alpha_0\times10^4$")
lapse.set_xlabel(r"Field clock $\phi$ (reduced Planck units)")
for axis in (metric,lapse):
    axis.axvline(data["phi_D_zero"],linestyle="--",linewidth=.8,color="#777777")
    axis.axhline(0,color="#aaaaaa",linewidth=.6)
    axis.spines[["top","right"]].set_visible(False)
    axis.set_xlim(track[0,0]-.0015,track[-1,0]+.0015)
fig.savefig(root/"homogeneous-metric-response.png",dpi=180)
