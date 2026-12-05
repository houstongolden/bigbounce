"""Compare massive-vector heat transfer with the earlier smooth portal."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import NullFormatter

from vector_portal import Current, VisibleEOS
from turnover import MASS_X, mixing_over_expansion

HERE = Path(__file__).resolve().parent
result = json.loads((HERE / "results.json").read_text())

fig, (rates, radiation) = plt.subplots(1, 2, figsize=(10.2, 4.3), layout="constrained")
eos = VisibleEOS(32, 96, 3073)
temperatures = np.geomspace(3e6, 3e9, 145)
colors = ["#927037", "#007c79", "#426b9f", "#a95177"]
rates.loglog(
    temperatures, [mixing_over_expansion(t, 3e8, 32, eos) for t in temperatures],
    linestyle="--", lw=1.8, color="#525562", label="Smooth turnover",
)
for case, color in zip(result["cases"], colors, strict=True):
    mass = case["mass_GeV"]
    current = Current(mass, 241)
    rates.loglog(temperatures, [current.mixing_over_h(t, eos) for t in temperatures],
                 lw=1.8, color=color, label=f"{mass/1e9:g} × 10⁹ GeV")
    radiation.scatter(mass/1e9, case["late"]["delta_N_eff"], s=45, color=color, zorder=3)
rates.axhline(1, color="#bbbfc5", lw=1)
rates.axvline(MASS_X, color="#bbbfc5", lw=1, ls=":")
rates.invert_xaxis()
rates.set(title="Heat exchange through expansion", xlabel="Common bath temperature (GeV)",
          ylabel=r"Near-equilibrium $\Gamma_{\rm mix}/H$")
rates.legend(loc="lower left", frameon=False, fontsize=8.5)
radiation.axhline(.114, color="#525562", lw=1.5, ls=":", label="ACT + Planck primary CMB")
radiation.axhline(.134, color="#525562", lw=1.5, ls="--", label="With lensing and BAO")
radiation.set_xscale("log")
radiation.set_xticks([.1,.3,1,3], labels=["0.1","0.3","1","3"])
radiation.xaxis.set_minor_formatter(NullFormatter())
radiation.set(title="Final hidden radiation", xlabel="Vector mass (10⁹ GeV)",
              ylabel=r"Extra radiation $\Delta N_{\rm eff}$", ylim=(.1,.145), xlim=(.083,3.6))
radiation.legend(loc="upper right", frameon=False, fontsize=8.5)
for panel in (rates, radiation):
    panel.spines[["top", "right"]].set_visible(False)
    panel.grid(axis="y", which="major", alpha=.15)
fig.savefig(HERE / "massive-vector.png", dpi=200, facecolor="white")
