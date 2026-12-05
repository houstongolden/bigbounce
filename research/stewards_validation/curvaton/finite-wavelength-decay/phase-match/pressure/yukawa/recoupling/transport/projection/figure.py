"""Render the acoustic survival and dark-radiation checks."""

import json
from math import exp, log, pi, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter
import numpy as np
from scipy.integrate import quad

from late_thermal import G_VISIBLE, M_GEV, PLANCK_REDUCED, delta_neff, visible_shear

HERE = Path(__file__).resolve().parent
report = json.loads((HERE / "results.json").read_text())
end = report["endpoint_temperature_GeV"]
expansion = sqrt(pi**2 * report["early_energy_count"] / 90) / PLANCK_REDUCED
modes = report["modes"]

fig, (acoustic, radiation) = plt.subplots(1, 2, figsize=(10.1, 4.35), layout="constrained")
colors = ["#286ca3", "#009487", "#ad4b68"]
physical = np.geomspace(1e4, .999*end, 260)
optical = np.array([
    quad(
        lambda ln_t: visible_shear(exp(ln_t) / M_GEV) * exp(-ln_t),
        log(temperature), log(end), epsabs=1e-19,
    )[0] for temperature in physical
])
for mode, color in zip(modes, colors, strict=True):
    frequency = mode["light_equivalent_frequency_Hz"] / 1000
    coefficient = (2/3) * mode["k_over_aT_visible"]**2 / expansion
    acoustic.loglog(physical, coefficient*optical, color=color, lw=2,
                    label=f"{frequency:.1f} kHz equivalent")
acoustic.axhline(1, color="#536173", alpha=.65, lw=1, linestyle="--")
acoustic.text(1.45e4, .53, "One amplitude e-fold", color="#536173", fontsize=9, ha="right")
acoustic.invert_xaxis()
acoustic.set(title="Visible acoustic attenuation", xlabel="Visible temperature (GeV)",
             ylabel="Accumulated amplitude optical depth")
acoustic.legend(loc="upper left", frameon=False, fontsize=8)

entropy = np.geomspace(10.75, G_VISIBLE, 200)
radiation.loglog(entropy, delta_neff(entropy), color="#286ca3", lw=2,
                 label="Common temperature at decoupling")
limits = report["dark_radiation"]["sidr_comparison"]
limit = limits[-1]["limit_95"]
radiation.axhline(limit, color="#ad4b68", linewidth=1.6, linestyle="--",
                   label=f"ACT + Planck + lensing + BAO limit ({limit:.3f})")
early = report["dark_radiation"]["immediate_decoupling_delta_N_eff"]
radiation.scatter(G_VISIBLE, early, color="#009487", zorder=5,
                  label=f"Immediate cutoff ({early:.3f})")
radiation.set(title="Relativistic hidden energy density", xlabel="Visible entropy degrees at decoupling",
              ylabel=r"Additional neutrino-equivalent radiation $\Delta N_{\rm eff}$",
              xlim=(10.1, 119), ylim=(.103, 4.2))
radiation.set_xticks([11, 20, 40, 60, 100], labels=["11", "20", "40", "60", "100"])
radiation.set_yticks([.134, .3, 1, 3], labels=["0.134", "0.3", "1", "3"])
radiation.xaxis.set_minor_formatter(NullFormatter())
radiation.yaxis.set_minor_formatter(NullFormatter())
radiation.legend(loc="upper right", frameon=False, fontsize=8)

for panel in (acoustic, radiation):
    panel.spines[["top", "right"]].set_visible(False)
    panel.grid(which="major", axis="both", alpha=.15)
fig.savefig(HERE / "thermal-survival.png", dpi=200, facecolor="white")
