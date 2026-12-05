"""Plot the curvature envelope and its implications for cutoff headroom."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from evaluate import envelope, turning_curvature

here = Path(__file__).resolve().parent
report = json.loads((here / "results.json").read_text())

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "text.color": "#252d3a", "axes.labelcolor": "#252d3a"})
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.3))

steps = np.linspace(0, .95, 250)
peak = [envelope(x)[0] for x in steps]
axes[0].plot(steps, peak, color="#176e67", linewidth=2.2, label="Peak over time and orientation")
axes[0].plot(steps, [turning_curvature(x) for x in steps], color="#505f79", linestyle="--",
            linewidth=1.5, label="At the volume minimum")
axes[0].set_yscale("log")
axes[0].set_title("Curvature rises as shear approaches the stiff term", loc="left", fontsize=11)
axes[0].set_xlabel("Shear / negative stiff amplitude")
axes[0].set_ylabel("Kretschmann scalar / isotropic reference")
axes[0].legend(frameon=False, fontsize=9)

cutoff = [item["cutoff_over_isotropic_curvature_scale"] for item in report["cutoffs"]]
limits = [item["max_shear_over_negative_stiff_amplitude"] for item in report["cutoffs"]]
scale = np.asarray(peak)**.25
visible = scale <= 4.02
axes[1].plot(scale[visible], steps[visible], color="#176e67", linewidth=2)
axes[1].scatter(cutoff, limits, color="#176e67", zorder=3)
axes[1].axhline(1, color="#505f79", linestyle="--", linewidth=1.4, label="Volume-bounce boundary")
axes[1].annotate("0.427 at twice the reference scale", (cutoff[2], limits[2]),
                 xytext=(2.12, .29), arrowprops={"arrowstyle": "-"}, fontsize=9)
axes[1].set_title("A curvature cutoff restricts the allowed shear", loc="left", fontsize=11)
axes[1].set_xlabel("Assumed cutoff / isotropic curvature scale")
axes[1].set_ylabel("Maximum shear / negative stiff amplitude")
axes[1].set_ylim(0, 1.08)
axes[1].legend(frameon=False, fontsize=9, loc="lower right")

for axis in axes:
    axis.grid(axis="y", alpha=.23)
    axis.set_axisbelow(True)
fig.suptitle("How anisotropy limits a homogeneous dust bounce", y=.97, fontsize=16, fontweight="bold")
fig.text(.5, .04, "Bianchi I effective fluid with zero anisotropic stress · illustrative curvature cutoffs", ha="center", fontsize=9)
fig.subplots_adjust(left=.09, right=.98, top=.83, bottom=.18, wspace=.33)
fig.savefig(here / "curvature-envelope.png", dpi=180)
