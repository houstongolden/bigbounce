"""Plot the retarded fundamental correction and third-harmonic generation."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

root=Path(__file__).resolve().parent
item=json.loads((root/"tensor-feedback.json").read_text())["cases"][-1]
trace=np.array(item["trace"])
fig,(amplitude,momentum)=plt.subplots(2,1,sharex=True,figsize=(8.1,6.3),layout="constrained")
fig.suptitle("Tensor feedback from the homogeneous and second-harmonic response",
             fontsize=14,weight="bold")
amplitude.plot(trace[:,0],1e10*trace[:,8],color="#256397",label=r"Fundamental correction, $k$")
amplitude.plot(trace[:,0],1e10*trace[:,6],color="#a0492b",label=r"Generated third harmonic, $3k$")
amplitude.plot(trace[:,0],1e10*(trace[:,1]-1),color="#606060",linestyle=":",label="Linear fundamental change")
amplitude.set_ylabel(r"Mode amplitude change $\times10^{10}$")
amplitude.legend(frameon=False,loc="upper left")
momentum.plot(trace[:,0],1e11*trace[:,3],color="#557465",label="From homogeneous metric")
momentum.plot(trace[:,0],1e11*trace[:,5],color="#7460a0",label=r"From metric at $2k$")
momentum.plot(trace[:,0],1e11*trace[:,9],color="#256397",label=r"Total fundamental correction")
momentum.plot(trace[:,0],1e11*trace[:,7],color="#a0492b",label=r"Generated third harmonic")
momentum.set_ylim(-7.2, 9.1)
momentum.set_ylabel(r"Momentum coefficient $\times10^{11}$")
momentum.set_xlabel(r"Field clock $\phi$ (reduced Planck units)")
momentum.legend(frameon=False,loc="upper left",ncol=2)
for axis in (amplitude,momentum):
    axis.axvline(item["crossing_phi"],color="#777777",linestyle="--",linewidth=.8)
    axis.axhline(0,color="#aaaaaa",linewidth=.7)
    axis.spines[["top","right"]].set_visible(False)
    axis.set_xlim(trace[0,0]-.001,trace[-1,0]+.001)
fig.savefig(root/"tensor-feedback.png",dpi=180)
