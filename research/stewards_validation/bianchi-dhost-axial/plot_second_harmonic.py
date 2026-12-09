"""Plot the scalar second harmonic and its auxiliary contact."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

root=Path(__file__).resolve().parent
record=json.loads((root/"second-harmonic-response.json").read_text())["cases"][-1]
data=np.array(record["track"])
fig,(response,contact)=plt.subplots(2,1,figsize=(7.7,5.9),sharex=True,layout="constrained")
fig.suptitle("Scalar second harmonic through the DHOST constraint zero",fontsize=15,weight="bold")
response.plot(data[:,0],1e10*data[:,1],color="#265e91")
response.set_ylabel(r"Curvature $Z_{2k}\times10^{10}$")
response.axhline(0,color="#888888",linewidth=.8)
contact.semilogy(data[:,0],data[:,5],color="#965136",label=r"Second harmonic, $2k$")
contact.semilogy(data[:,0],data[:,6],color="#537759",linestyle="--",label="Homogeneous")
contact.legend(frameon=False,loc="upper center",ncol=2)
contact.set_ylabel(r"Auxiliary quartic term $\Delta H_4/\mathcal{V}$")
contact.set_xlabel(r"Field clock $\phi$ (reduced Planck units)")
for axis in (response,contact):
    axis.axvline(record["phi_crossing"],color="#757575",linestyle=":",linewidth=1)
    axis.set_xlim(data[0,0]-.001,data[-1,0]+.001)
    axis.spines[["right","top"]].set_visible(False)
fig.savefig(root/"second-harmonic-response.png",dpi=180)
