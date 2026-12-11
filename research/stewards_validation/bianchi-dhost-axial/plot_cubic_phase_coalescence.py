"""Plot projective phase roots along the inherited-state interpolation."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from cubic_phase_coalescence import lineage, zeros_in_half_turn

ROOT = Path(__file__).resolve().parent
cases = json.loads((ROOT/"cubic-phase-history.json").read_text())
checks = json.loads((ROOT/"cubic-phase-coalescence.json").read_text())["DOP853"]
ground, ink, muted = "#101a29", "#edf3fc", "#a3b3c9"
colors = ("#ffd09d", "#bfd8ff", "#87cfc2")

fig, axes = plt.subplots(1, 3, figsize=(12, 4.7), facecolor=ground, sharey=True)
fig.subplots_adjust(left=.095, right=.97, top=.73, bottom=.22, wspace=.20)
for axis, case, check, color in zip(axes, cases, checks, colors, strict=True):
    fresh, delta = lineage(case)
    x, y = [], []
    for weight in np.linspace(0., 1., 1001):
        roots = zeros_in_half_turn(fresh+weight*delta)
        x.extend([weight]*len(roots))
        y.extend(np.degrees(roots))
    axis.scatter(x, y, color=color, s=1.4, linewidths=0)
    for event in check["transitions"]:
        axis.scatter(event["weight"], np.degrees(event["theta"]), color=ink, s=34, linewidths=0, zorder=3)
        axis.annotate("21.0%", (event["weight"], np.degrees(event["theta"])),
                      xytext=(9,9), textcoords="offset points", color=ink, fontsize=10)
    axis.set_title(f"Wavenumber {case['wavenumber_factor']:.1f} × reference", color=ink,
                   loc="left", fontsize=12, pad=10)
    axis.set_facecolor(ground)
    axis.set_xlim(0., 1.)
    axis.set_ylim(0., 180.)
    axis.set_xticks([0., .25, .5, .75, 1.], ["0%", "25%", "50%", "75%", "100%"])
    axis.set_yticks([0, 45, 90, 135, 180])
    axis.tick_params(axis="both", length=0, colors=muted, labelsize=9)
    axis.grid(color="#304159", linewidth=.7)
    for spine in axis.spines.values():
        spine.set_visible(False)
axes[0].set_ylabel("Incoming phase (degrees)", color=muted, fontsize=10, labelpad=9)
fig.text(.075, .92, "Two phase crossings merge in the longer mode", color=ink, fontsize=22, weight="bold")
fig.text(.075, .85, "Zero locations as earlier higher-order state is progressively carried", color=muted, fontsize=11)
fig.text(.525, .09, "Fraction of inherited higher-order state kept", ha="center", color=muted, fontsize=11)
fig.savefig(ROOT/"cubic-phase-coalescence.png", dpi=170, facecolor=ground)
