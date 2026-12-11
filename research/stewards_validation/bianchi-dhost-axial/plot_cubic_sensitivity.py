"""Plot the signed exit coefficient and attribution share for each tested preparation."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
rows = json.loads((ROOT/"cubic-sensitivity.json").read_text())
ground, ink, muted = "#101a29", "#edf3fc", "#a3b3c9"
colors = {"displacement": "#e9af79", "velocity": "#8bcbbf"}

fig, (coefficient, share) = plt.subplots(1, 2, figsize=(11.5, 5.6), sharey=True, facecolor=ground)
fig.subplots_adjust(left=.24, right=.965, top=.75, bottom=.18, wspace=.20)
y_positions = np.arange(len(rows))[::-1]
for axis in (coefficient, share):
    axis.set_facecolor(ground)
    axis.grid(axis="x", color="#304159", linewidth=.8)
    axis.tick_params(axis="both", length=0, colors=muted, labelsize=10)
    axis.set_yticks(y_positions, [row["case"].capitalize() for row in rows])
    for spine in axis.spines.values():
        spine.set_visible(False)
coefficient.set_xscale("symlog", linthresh=50)
coefficient.set_xticks([-1e4, -1e3, -1e2, 0, 1e2, 1e3, 1e4])
coefficient.set_xlabel("Signed coefficient · symmetric log axis", color=muted, labelpad=12)
share.set_xlabel("Share of absolute contributions (%) · zoomed", color=muted, labelpad=12)
share.set_xlim(94, 100.5)
share.set_xticks([94, 96, 98, 100])
coefficient.set_title("Outgoing third harmonic", loc="left", color=ink, fontsize=14, pad=12)
share.set_title("Forcing before the bridge", loc="left", color=ink, fontsize=14, pad=12)
for y, row in zip(y_positions, rows, strict=True):
    if not row["passes_transition_screen"]:
        share.text(97, y, "Outside sampled stability screen", ha="center", va="center", color=muted, fontsize=9)
        continue
    for (phase, color), offset in zip(colors.items(), (.13, -.13), strict=True):
        result = row["results"][phase]
        coefficient.scatter(result["total"], y+offset, color=color, linewidths=0, s=46, zorder=3)
        share.scatter(100*result["before_bridge_absolute_share"], y+offset, color=color, linewidths=0, s=46, zorder=3)

fig.text(.07, .92, "A large earlier contribution, a sensitive outgoing amplitude",
         color=ink, fontsize=20, weight="bold")
fig.text(.07, .86, "One change at a time around the reference smooth-bridge preparation",
         color=muted, fontsize=11)
for left, (phase, color) in zip((.35, .62), colors.items(), strict=True):
    fig.text(left, .052, f"●  {phase.capitalize()} input", color=color, fontsize=11)
fig.savefig(ROOT/"cubic-sensitivity.png", dpi=170, facecolor=ground)
