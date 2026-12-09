"""Show the phase dependence of the cubic tensor response."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

root=Path(__file__).resolve().parent
cases=json.loads((root/"tensor-phase-scan.json").read_text())["cases"]
record=cases[-1]
theta=np.linspace(-np.pi/2,np.pi/2,601)
x,y=np.cos(theta),np.sin(theta)
outputs=np.column_stack((x**3,x*x*y,x*y*y,y**3))@np.array(record["coefficients"])
fig,(modes,phase,scale)=plt.subplots(3,1,figsize=(8.0,8.8),layout="constrained")
fig.suptitle("Incoming phase changes the residual at a tensor antinode",fontsize=15,weight="bold")
modes.plot(theta/np.pi,1e7*outputs[:,0],color="#276596",label=r"Fundamental, $k$")
modes.plot(theta/np.pi,1e7*outputs[:,1],color="#a45136",label=r"Third harmonic, $3k$")
modes.set(title=r"Two outgoing harmonics, $K_\mathrm{in}/|H_\mathrm{in}|=0.50$",
          ylabel=r"Cubic amplitude $\times10^7$",xlim=(-.5,.5))
modes.legend(loc="upper left",frameon=False,ncol=2)
modes.set_ylim(-3.0,3.5)
modes.axhline(0,color="#888888",linewidth=.8)
phase.plot(theta/np.pi,1e10*(outputs[:,0]+outputs[:,1]),color="#52785f",label="Antinode sum")
for check in record["check_phases"]:
    phase.scatter(check["theta_over_pi"],1e10*sum(check["exit"][:2]),
                  facecolor="white",edgecolor="#52785f",zorder=5,s=23)
phase.axvline(0,color="#888888",linestyle=":",linewidth=.8)
phase.axhline(0,color="#888888",linewidth=.8)
phase.set(xlabel=r"Incoming phase $\theta/\pi$",ylabel=r"Cubic amplitude coefficient $\times10^{10}$",
          title="Sum of the two amplitudes at an antinode")
phase.set_xlim(-.5,.5)
k=[r["entry_ratio"] for r in cases]
for key,color,label in (("outgoing_antinode_maximum","#52785f","Antinode sum"),
                        ("outgoing_fundamental_maximum","#276596","Fundamental")):
    envelope=[abs(r[key]["coefficient"]) for r in cases]
    scale.loglog(k,envelope,"o-",color=color,label=label)
scale.legend(loc="center left",frameon=False)
scale.set_xticks(k,labels=["0.05","0.10","0.25","0.50"])
scale.xaxis.set_minor_formatter(plt.NullFormatter())
scale.set(xlabel=r"Incoming $K_\mathrm{in}/|H_\mathrm{in}|$",ylabel="Maximum absolute coefficient",
          title="Outgoing envelope over incoming phase")
for axis in (modes,phase,scale):
    axis.spines[["top","right"]].set_visible(False)
fig.savefig(root/"tensor-phase-scan.png",dpi=180)
