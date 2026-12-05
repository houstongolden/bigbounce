"""Show the portal mass transition and its dependence on transition temperature."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter

HERE = Path(__file__).resolve().parent
result = json.loads((HERE/"symmetry-results.json").read_text())
fig, (history, power) = plt.subplots(1,2,figsize=(9.5,3.9),layout="constrained")
rows = result["central_history"]
epochs = [row["H_over_reference"] for row in rows]
history.semilogx(epochs,[row["vector_mass_GeV"]/3e8 for row in rows],
                 lw=2,color="#246b9c",label="Vector mass / vacuum mass")
history.semilogx(epochs,[row["cumulative_comoving_curvaton_loss"] for row in rows],
                 lw=2,color="#a34369",label="Comoving curvaton energy lost")
history.axvline(1,color="#596779",alpha=.6,ls=":",lw=1)
history.invert_xaxis()
history.set(title="Mass turns on before most decay",xlabel=r"$H/\Gamma_{\rm ref}$",
            ylabel="Fraction",ylim=(-.02,1.05))
history.legend(loc="lower right",frameon=False,fontsize=8.5)

cases = result["temperatures"]
x = [row["symmetry"]["curvature_crossing_GeV"]/1e9 for row in cases]
y = [100*(row["curvature_power_relative_to_original"]-1) for row in cases]
power.semilogx(x,y,marker="o",linewidth=1.7,color="#26746d",
               label="Temperature-dependent mass")
fixed=100*(result["fixed_mass_control"]["curvature_power_relative_to_original"]-1)
power.axhline(fixed,color="#596779",alpha=.75,ls="--",lw=1.4,label="Fixed-mass control")
power.set(title="Curvature depends on when the mass turns on",
          xlabel=r"Thermal curvature scale $T_0$ ($10^9$ GeV)",
          ylabel="Curvature power shift (%)",xlim=(.245,18),ylim=(-3.0,-.5))
power.set_xticks([.3,1,3,10,15],labels=["0.3","1","3","10","15"])
power.xaxis.set_minor_formatter(NullFormatter())
power.legend(loc="upper right",frameon=False,fontsize=8.5)
for panel in (history,power):
    panel.spines[["right","top"]].set_visible(False)
    panel.grid(axis="y",alpha=.16)
fig.savefig(HERE/"symmetry-transition.png",dpi=200,facecolor="white")
