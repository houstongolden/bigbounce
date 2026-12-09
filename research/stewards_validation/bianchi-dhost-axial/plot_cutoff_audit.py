"""Visualize the contracting-branch length and the entry WKB diagnostic."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


root = Path(__file__).parent
branch = json.loads((root/"branch-extension-results.json").read_text())
cutoff = json.loads((root/"cutoff-audit-results.json").read_text())
turn, entry = branch["phi_turnaround"], branch["entry_phi"]
phi = branch["plot"]["phi"]
hubble = 1e5*np.array(branch["plot"]["H"])
dark, plate = "#10171c", "#142028"
ink, mute = "#eff6f8", "#acbcc6"
mint, coral = "#85cdbc", "#f5ad8c"
fig, (a,b) = plt.subplots(1,2,figsize=(11.5,4.9),facecolor=dark)
for ax in (a,b):
    ax.set_facecolor(plate)
    ax.tick_params(colors=mute)
    ax.grid(axis="y",alpha=.2,color=mute)
    for spine in ax.spines.values():
        spine.set_visible(False)
a.axvspan(turn,0,color=mint,alpha=.12)
a.axhline(0,color=mute,linestyle=":",linewidth=1)
a.axvline(turn,color=mute,linestyle=":",linewidth=1)
a.axvline(entry,color=mute,linestyle=":",linewidth=1)
a.plot(phi,hubble,color=mint,linewidth=2.2)
a.annotate("Turnaround",(turn,0),xytext=(-.48,-1),color=ink,
           arrowprops={"arrowstyle":"-", "color":mute})
a.set_title("Only 0.0152 e-folds of contraction",loc="left",color=ink,fontsize=13,pad=14)
a.set_xlabel("Background scalar field φ",color=mute,labelpad=9)
a.set_ylabel(r"$H$ in units of $10^{-5} M_\mathrm{Pl}$",color=mute,labelpad=9)

momenta = np.geomspace(3e-6,300,300)
p0 = .5*abs(cutoff["entry_H"])
data = np.array([max(row["entry_drift_at_ratio_half"]) for row in cutoff["sampled_quadratic_screen"]])
for eps, style, color in ((min(data),":",coral),(max(data),"-",coral)):
    b.loglog(momenta,eps*p0/momenta,linestyle=style,color=color,linewidth=1.8)
b.axhline(.1,color=mute,linestyle=":",linewidth=1)
b.axvline(1,color=mute,linestyle=":",linewidth=1)
b.scatter([p0],[max(data)],color=coral,zorder=3,s=22)
b.annotate("Largest tested wavenumber",(p0,max(data)),xytext=(5e-5,8e5),
           color=ink,fontsize=9,arrowprops={"arrowstyle":"-", "color":mute})
b.annotate("Reference at the Planck mass",(1,5),xytext=(.001,1.2),
           color=ink,fontsize=9,arrowprops={"arrowstyle":"-", "color":mute})
b.set_xlim(3e-6,300)
b.set_ylim(.015,3e6)
b.set_title("The internal entry is nonadiabatic",loc="left",color=ink,fontsize=13,pad=14)
b.set_xlabel(r"Entry physical wavenumber $K_\mathrm{in}/M_\mathrm{Pl}$",color=mute,labelpad=9)
b.set_ylabel(r"Largest entry $|\dot\omega/\omega^2|$ per angle",color=mute,labelpad=9)
fig.text(.085,.918,"The reconstructed cubic branch needs an exterior matching prescription",
         color=ink,fontsize=17,weight="bold")
fig.text(.085,.855,"Positive-g Case 1 · 1% incoming shear · shaded region is the connected contracting phase",
         color=mute,fontsize=10)
fig.text(.085,.03,"Frequency curves show the linear principal diagnostic and its angular range. Their extrapolation is not an EFT cutoff.",
         color=mute,fontsize=9)
fig.subplots_adjust(left=.105,right=.967,top=.74,bottom=.205,wspace=.37)
fig.savefig(root/"cutoff-branch-audit.png",dpi=160,facecolor=dark)
