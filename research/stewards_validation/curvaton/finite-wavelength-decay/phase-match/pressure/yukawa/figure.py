"""Plot the onset thermal-force budget and decay-width requirement."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from check import onset

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "results.json").read_text())["diagnostics"][0]
t = data["T_over_m_onset"]
safe = data["weak_onset_budget_y"]
vacuum = data["vacuum_width_coupling"]["y"]
matched = data["pauli_matched_coupling"]["y"]
y = np.linspace(0, 1.08*matched, 150)
force = np.array([onset(y_i,t)["thermal_force_over_vacuum"] for y_i in y])
width = data["pauli_width_fraction_at_decay"]*(y/vacuum)**2

fig, (start, end) = plt.subplots(2, 1, sharex=True, figsize=(8.1, 6.3))
fig.subplots_adjust(left=.16, right=.95, top=.79, bottom=.13, hspace=.24)
ink, green, red = "#172536", "#176b6c", "#aa4b35"
fig.text(.16, .93, "One Yukawa coupling, two constraints", fontsize=20, weight="bold", color=ink)
fig.text(.16, .88, "Equilibrated Dirac fermion · BigBounce benchmark history",
         fontsize=11, color="#48586d")
scale = 1e4
for ax in (start, end):
    ax.axvspan(0, scale*safe, alpha=.08, color=green)
    ax.axvline(scale*matched, color="#8693a4", ls=":", zorder=1)
    ax.spines[["right", "top"]].set_visible(False)
    ax.grid(axis="y", alpha=.16)
    ax.set_xlim(0, scale*y[-1])
start.plot(scale*y, force, color=red, lw=2)
start.axhline(.1, color="#536879", ls="--", lw=1)
start.scatter([scale*matched], [onset(matched,t)["thermal_force_over_vacuum"]], color=red, zorder=3)
start.set_ylabel("Thermal / vacuum force")
start.text(.12,.24,"10% onset budget",color="#48586d",fontsize=10)
end.plot(scale*y, width, color=green, lw=2)
end.axhline(1, color="#536879", ls="--", lw=1)
end.scatter([scale*safe,scale*matched], [data["pauli_width_fraction_at_budget"],1], color=green, zorder=3)
end.set_ylabel("On-shell / required width")
end.set_xlabel(r"Yukawa coupling $y$ ($10^{-4}$)")
end.text(.12,1.05,"Required decay width",color="#48586d",fontsize=10)
fig.savefig(HERE / "yukawa-budget.png", dpi=190, facecolor="white")
