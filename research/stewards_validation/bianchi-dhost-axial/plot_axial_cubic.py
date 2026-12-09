"""Render the exact-branch axial cubic diagnostic."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parent
data = json.loads((root/"axial-cubic-results.json").read_text())["native_crossing_scan"]
track = np.array(data["unequal_triad_track"])
crossing = data["phi_crossing"]
fig, (constraint, vertices) = plt.subplots(2, 1, sharex=True, figsize=(8.4, 6.5),
                                            layout="constrained", height_ratios=(1, 1.7))
fig.suptitle("Axial scalar–tensor interactions through the constraint zero", fontsize=16, weight="bold")
constraint.plot(track[:,0], 1e4*track[:,1], color="#276289", label=r"$10^4 D$")
constraint.plot(track[:,0], 1e4*track[:,2], color="#a7531e", label=r"$10^4 C$")
constraint.scatter([crossing], [0], color="#276289", zorder=3, s=26)
constraint.legend(loc="upper right", frameon=False, ncol=2)
constraint.set_ylabel("Constraint coefficients")

for index, color, name in [(0,"#276289",r"$\zeta\,t_a t_b$"), (3,"#af4d2f",r"$\zeta\,\bar v_a\bar v_b$"),
                           (5,"#63609c",r"$\bar u\,t_a\bar v_b$"), (6,"#32825b",r"$\bar u\,\bar v_a t_b$")]:
    vertices.plot(track[:,0],track[:,3+index],color=color,label=name)
vertices.set_ylim(-2.35, 1.65)
vertices.set_ylabel(r"Coefficient in $\mathcal{H}_3/(2\mathcal{V} H_{\rm in}^2)$")
vertices.set_xlabel(r"Background field clock $\phi$ in reduced Planck units")
vertices.legend(loc="upper left", bbox_to_anchor=(.01,.99), frameon=False, ncol=2)
constraint.annotate(r"$D=0$", (crossing,0), xytext=(10,7), textcoords="offset points", color="#276289")
for axis in (constraint,vertices):
    axis.axvline(crossing, color="#555555", linestyle="--", linewidth=.9)
    axis.spines[["top","right"]].set_visible(False)
    axis.tick_params(direction="out")
    axis.set_xlim(track[0,0],track[-1,0])
fig.savefig(root/"axial-cubic-crossing.png",dpi=180)
