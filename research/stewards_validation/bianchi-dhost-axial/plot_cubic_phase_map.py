"""Show the signed third harmonic across a half turn of the incoming phase."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
rows = json.loads((ROOT/"cubic-phase-map.json").read_text())
ground, ink, muted = "#101a29", "#edf3fc", "#a3b3c9"
hues = ("#bfd8ff", "#e9af79", "#8bcbbf")
angle = np.linspace(0., np.pi, 601)
cosine, sine = np.cos(angle), np.sin(angle)

fig, axes = plt.subplots(1, 3, figsize=(12, 4.7), facecolor=ground)
fig.subplots_adjust(left=.085, right=.975, top=.73, bottom=.20, wspace=.24)
for axis, row, color in zip(axes, rows, hues, strict=True):
    a, b, c, d = row["coefficients"]
    values = a*cosine**3 + b*cosine**2*sine + c*cosine*sine**2 + d*sine**3
    limit = np.max(np.abs(values))*1.15
    axis.set_facecolor(ground)
    axis.set_title(f"Launch clock {row['input_phi']:.1f}".replace("-", "−"), color=ink, loc="left", fontsize=13)
    axis.plot(np.degrees(angle), values, color=color, linewidth=2.1)
    axis.axhline(0, color="#60748e", linewidth=1)
    axis.set_xlim(-3, 183)
    axis.set_ylim(-limit, limit)
    axis.set_xticks([0, 45, 90, 135, 180])
    axis.tick_params(axis="both", length=0, colors=muted, labelsize=9)
    axis.grid(axis="x", color="#304159", linewidth=.7)
    for spine in axis.spines.values():
        spine.set_visible(False)
    roots = [np.degrees(root["theta"]) for root in row["half_turn_roots"]]
    axis.scatter(roots, [0]*len(roots), color=color, edgecolors=ground, s=42, linewidths=1, zorder=3)

fig.text(.073, .91, "Three crossings per half turn", color=ink, fontsize=22, weight="bold")
fig.text(.073, .84, "Signed third harmonic from the classical incoming phase", color=muted, fontsize=12)
fig.text(.53, .075, "Incoming phase in degrees   ·   Separate vertical scales", ha="center", color=muted, fontsize=11)
fig.savefig(ROOT/"cubic-phase-map.png", dpi=170, facecolor=ground)
