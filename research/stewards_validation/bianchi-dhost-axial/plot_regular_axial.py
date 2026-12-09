"""Plot the two independent axial transfer solutions through the constraint zero."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

here = Path(__file__).parent
data = json.loads((here / "regular-transfer-results.json").read_text())["results"]
fig, panels = plt.subplots(1, 2, figsize=(10.7, 4.6), facecolor="#101318")
selected = data["one_percent_shear_mixed"][-1]
for ax in panels:
    ax.set_facecolor("#101318")
    ax.axvline(selected["phi_pole"], color="#ffba92", linestyle=":", linewidth=1.5)
    ax.grid(axis="y", alpha=.19)
    ax.tick_params(colors="#b2bdcd")
    ax.set_xlabel("Background scalar field φ", color="#b2bdcd", labelpad=10)
    for spine in ax.spines.values():
        spine.set_visible(False)
for key, color, label in (("isotropic_mixed", "#97a9c8", "Isotropic"),
                          ("one_percent_shear_mixed", "#77d3c0", "1% incoming shear")):
    row = data[key][-1]
    panels[0].plot(row["plot_phi"], [1e6*(v-1) for v in row["plot_zeta_for_unit_initial_curvature"]],
                   color=color, linewidth=2.2, label=label)
    panels[1].plot(row["plot_phi"], [1e7*v for v in row["plot_zeta_for_unit_initial_momentum"]],
                   color=color, linewidth=2.2)
panels[0].set_title(r"Unit curvature input · $(\zeta-1)\times10^6$", loc="left", color="#eef2f8", fontsize=12, pad=10)
panels[1].set_title(r"Unit momentum input · $\zeta\times10^7$", loc="left", color="#eef2f8", fontsize=12, pad=10)
dot = plt.Line2D([0],[0],color="#ffba92",linestyle=":",label="Sheared constraint zero")
handles, labels = panels[0].get_legend_handles_labels()
fig.legend([*handles,dot],[*labels,"Sheared constraint zero"],loc="upper left",
           bbox_to_anchor=(.091,.86),frameon=False,ncol=3,labelcolor="#d0daea",fontsize=10)
fig.text(.10,.92,"Axial solutions remain finite through the constraint zero",
         color="#eef2f8", fontsize=18,weight="bold")
fig.text(.10,.025,r"Mixed DHOST correction · entry $K/|H|=0.5$ · independent normalized input solutions",
         color="#b2bdcd",fontsize=10)
fig.subplots_adjust(left=.11,right=.97,top=.71,bottom=.22,wspace=.27)
fig.savefig(here / "regular-axial-transfer.png", dpi=160, facecolor=fig.get_facecolor())
