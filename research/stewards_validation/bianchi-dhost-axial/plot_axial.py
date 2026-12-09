"""Plot minima of the axial sound-speed screen against the isotropic control."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

root = Path(__file__).parent
data = json.loads((root / "result.json").read_text())
labels = ("bare", "x2", "x3", "mixed")
keys = ("isotropic", "axial_at_incoming_one_percent")
values = [[data[key]["candidates"][label]["minimum_axis_scalar_speed_squared"]
           for label in labels] for key in keys]
fig, ax = plt.subplots(figsize=(9.6, 4.8), facecolor="#101318")
ax.set_facecolor("#101318")
for values_set, offset, color, label in zip(
    values, (-.17, .17), ("#97a9c8", "#77d3c0"),
    ("Isotropic control", "1% incoming shear, axial mode"), strict=True,
):
    positions = [i+offset for i in range(4)]
    ax.bar(positions, values_set, width=.32, color=color, label=label)
    for x, v in zip(positions, values_set, strict=True):
        ax.text(x, v+(.019 if v>=0 else -.021), f"{v:.3f}",
                color="#e2e9f3", ha="center", va="bottom" if v>=0 else "top", fontsize=9)
ax.axhline(0, color="#b3becd", linewidth=.8)
ax.set_ylim(-.62,.54)
ax.set_xticks(range(4), ("Bare", r"$5000X^2$", r"$2{\times}10^6 X^3$", "Mixed"))
ax.tick_params(colors="#acb8c8")
ax.grid(axis="y", alpha=.15)
for spine in ax.spines.values():
    spine.set_visible(False)
ax.set_ylabel(r"Minimum axial scalar $c_s^2$", color="#acb8c8", labelpad=9)
fig.text(.12,.925,"Two DHOST corrections pass the axial gradient screen",color="#eef2f8",
         fontsize=18,weight="bold")
fig.legend(*ax.get_legend_handles_labels(),loc="upper left",bbox_to_anchor=(.11,.87),
           ncol=2,frameon=False,labelcolor="#d5dfec",fontsize=10)
fig.text(.12,.045,"Numerical minima on the specified trajectory over −0.16 ≤ φ ≤ 0.16",
         color="#acb8c8",fontsize=10)
fig.subplots_adjust(left=.13,right=.97,top=.73,bottom=.17)
fig.savefig(root / "dhost-axial-screen.png",dpi=160,facecolor=fig.get_facecolor())
