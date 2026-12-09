"""Plot direction-dependent pre-bounce spectator power from the receipt."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import NullLocator, PercentFormatter

root = Path(__file__).parent
data = json.loads((root / "result.json").read_text())["rows"]
k = [row["K_f_over_isotropic_h_f"] for row in data]
fig, ax = plt.subplots(figsize=(8.8, 4.8), facecolor="#101318")
ax.set_facecolor("#101318")
for key, label, color in (
    ("transverse_to_isotropic", "Across shear axis", "#77d3c0"),
    ("axial_to_isotropic", "Along shear axis", "#ffad80"),
    ("monopole_to_isotropic", "Angular mean", "#d2dae6"),
):
    shifts = [100 * (row["reference"][key] - 1) for row in data]
    ax.plot(k, shifts, marker="o", markersize=6, linewidth=2.2, color=color, label=label)
ax.set_xscale("log")
ax.set_xticks(k, ["0.05", "0.10", "0.25", "0.50"])
ax.xaxis.set_minor_locator(NullLocator())
ax.set_yticks([-30, -15, 0, 15, 30])
ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
ax.set_xlabel(r"Final physical wave number divided by reference $|H|$", color="#d2dae6", labelpad=13)
ax.tick_params(colors="#a8b5c5")
ax.grid(axis="y", alpha=0.17)
for spine in ax.spines.values():
    spine.set_visible(False)
ax.legend(frameon=False, labelcolor="#d2dae6", loc="lower center",
          bbox_to_anchor=(.5, 1.028), ncol=3, fontsize=10)
fig.text(.10, .92, "Angular averaging hides directional power", color="#f0f3f8", fontsize=19, weight="bold")
fig.text(.10, .85, "Change from isotropic spectator power at the same final physical wavelength", color="#a8b5c5", fontsize=10)
fig.subplots_adjust(left=.12, right=.96, top=.73, bottom=.18)
fig.savefig(root / "spectator-transfer.png", dpi=160, facecolor=fig.get_facecolor())
