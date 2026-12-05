"""Plot the explicit mediator population and curvaton conversion history."""

import json
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
data = json.loads((HERE/"active-mediator-results.json").read_text())
history = data["central_history"]
x = [row["H_over_reference"] for row in history]
fig, (energy, conversion) = plt.subplots(1,2,figsize=(9.2,3.8),layout="constrained")

energy.loglog(x, [row["curvaton_fraction"] for row in history], color="#a14369",
              linewidth=2, label="Curvaton")
energy.loglog(x, [row["mediator_fraction"] for row in history], color="#26756d",
              linewidth=2, label="Massive vector")
energy.set(title="Energy carried during decay", ylabel="Fraction of total energy",
           ylim=(1e-4,1))
energy.legend(loc="lower left", frameon=False)

conversion.semilogx(x, [row["hidden_to_visible_temperature"] for row in history],
                    linewidth=2, color="#28689a", label="Hidden / visible temperature")
conversion.semilogx(x, [row["cumulative_comoving_curvaton_loss"] for row in history],
                    linewidth=2, color="#a14369", label="Comoving curvaton energy lost")
conversion.set(title="Temperature and conversion", ylabel="Ratio or fraction",ylim=(0,1.5))
conversion.legend(loc="upper left", frameon=False, fontsize=8.5)
for panel in (energy, conversion):
    panel.axvline(1, linewidth=1, linestyle=":", color="#62717c")
    panel.set_xlabel(r"$H/\Gamma_{\rm ref}$")
    panel.invert_xaxis()
    panel.spines[["right","top"]].set_visible(False)
    panel.grid(axis="y", alpha=.15)
fig.savefig(HERE/"active-mediator.png",dpi=200,facecolor="white")
