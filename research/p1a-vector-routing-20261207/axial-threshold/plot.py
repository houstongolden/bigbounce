"""Render the spectral threshold and convergence of its singular term."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).parent
case_rows = json.loads((root / "result.json").read_text())["cases"]
rows = sorted((row for row in case_rows if row["mass"] == 1.0),
              key=lambda row: row["delta_over_mass"])
delta = np.array([row["delta_over_mass"] for row in rows])
exact = np.array([row["singular"] for row in rows])
leading = np.array([row["leading"] for row in rows])

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
    "axes.spines.right": False, "axes.labelcolor": "#173048", "xtick.color": "#173048",
    "ytick.color": "#173048", "text.color": "#173048", "axes.edgecolor": "#7890a4",
})
fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.1), layout="constrained")
fig.suptitle("What changes when the axial field reaches the mass", fontsize=17,
             fontweight="bold", x=0.02, ha="left")

p = np.linspace(-1.4, 1.4, 800)
for field, color, style in ((0.8, "#436985", "-"), (1.0, "#91602b", "--"), (1.2, "#146b61", "-")):
    left.plot(p, abs(np.hypot(p, 1) - field), label=f"b/m = {field:.1f}",
              color=color, linestyle=style, linewidth=2)
nodes = np.array([-1, 1]) * np.sqrt(1.2**2 - 1)
left.scatter(nodes, np.zeros(2), color="#146b61", zorder=4, s=24)
left.set(xlabel=r"Longitudinal momentum $p_z/m$",
         ylabel=r"Energy $E_-/m$", ylim=(-0.025, 1))
left.legend(frameon=False, fontsize=10, loc="upper center")

right.loglog(delta, leading, color="#91602b", linestyle="--", linewidth=2,
             label=r"Leading $(b-m)^{7/2}$")
right.loglog(delta, exact, color="#146b61", marker="o", markersize=4,
             linestyle="none", label="Exact integral")
right.set(
          xlabel=r"Distance from threshold $(b-m)/m$", ylabel=r"Contribution $\Delta f_{\rm sing}/m^4$")
right.legend(frameon=False, fontsize=10, loc="upper left")
for axis, title in ((left, "Lower branch along the field"), (right, "Nonanalytic potential above threshold")):
    axis.set_title(title, loc="left", fontweight="bold", pad=12)
    axis.xaxis.set_tick_params(which="both", direction="out")
    axis.yaxis.set_tick_params(which="both", direction="out")

fig.savefig(root / "threshold.png", dpi=180, facecolor="white")
