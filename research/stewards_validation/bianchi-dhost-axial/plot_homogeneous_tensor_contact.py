"""Plot the homogeneous lapse source and the independent shape impulse."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter
import numpy as np

root = Path(__file__).resolve().parent
data = json.loads((root/"homogeneous-tensor-contact.json").read_text())
result = data["result"]
track = np.array(result["track"])
figure,(stress,impulse) = plt.subplots(2,1,figsize=(8.2,6.6),layout="constrained")
figure.suptitle("A tensor pair can drive shape when the lapse source vanishes", fontsize=15,weight="bold")
stress.axhline(0,color="#787878", linewidth=.8)
stress.plot(track[:,0],track[:,2],color="#295c87",label=r"Lapse source $S/Q$")
stress.plot(track[:,0],3-track[:,2]/2,color="#a0472b",label=r"Shape force $\dot P_e/(\mathcal{V}Q)$")
for crossing in result["stress_zero_phi"]:
    stress.axvline(crossing,color="#797979",linestyle="--",linewidth=.8)
    stress.scatter([crossing,crossing],[0,3],color=["#295c87","#a0472b"],zorder=4,s=20)
stress.set(xlabel=r"Field clock $\phi$ (reduced Planck units)",ylabel="Source coefficients",
           title="Frozen equipartition")
stress.set_xlim(track[0,0],track[-1,0])
stress.set_ylim(-9.2,10.0)
stress.legend(frameon=False,loc="upper center",ncol=2)
samples=data["standing_wave_shape_impulse"]
k=np.array([row["entry_K_over_abs_H"] for row in samples])
change=np.array([row["canonical_shape_impulse_over_momentum_unit"] for row in samples])
fine=np.geomspace(k[0],k[-1],60)
impulse.loglog(fine,change[0]*(fine/k[0])**2,color="#9a9a9a",linewidth=1.1,label=r"$K_{\mathrm{in}}^2$ scaling")
impulse.loglog(k,change,"o",color="#a0472b",markersize=5,label="Integrated standing wave")
impulse.set(xlabel=r"$K_{\mathrm{in}}/|H_{\mathrm{in}}|$",
            ylabel=r"$\Delta P_e/(\mathcal{V}_{\mathrm{in}}|H_{\mathrm{in}}|)$",
            title="Time evolution between the two internal slices")
impulse.set_xticks(k,labels=["0.05","0.10","0.25","0.50"])
impulse.xaxis.set_minor_formatter(NullFormatter())
impulse.legend(frameon=False,loc="upper left")
for axis in (stress,impulse):
    axis.spines[["top","right"]].set_visible(False)
figure.savefig(root/"homogeneous-shape-source.png",dpi=180)
