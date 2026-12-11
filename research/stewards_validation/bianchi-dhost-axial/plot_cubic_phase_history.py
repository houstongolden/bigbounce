"""Compare signed phase maps with the same linear wave at the matching clock."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
rows = json.loads((ROOT/"cubic-phase-history.json").read_text())
ground, ink, muted = "#101a29", "#edf3fc", "#a3b3c9"
styles = {
    "fresh": ("Clear higher orders at matching", "#87cfc2", "--"),
    "history": ("Carry earlier higher orders", "#ffd09d", "-"),
}
angle = np.linspace(0., np.pi, 601)
cosine, sine = np.cos(angle), np.sin(angle)
polynomials = np.array([cosine**3, cosine**2*sine, cosine*sine**2, sine**3])

fig, axes = plt.subplots(1, 3, figsize=(12, 5.25), facecolor=ground)
fig.subplots_adjust(left=.08, right=.975, top=.73, bottom=.23, wspace=.26)
for axis, row in zip(axes, rows, strict=True):
    axis.set_facecolor(ground)
    axis.set_title(f"Wavenumber {row['wavenumber_factor']:.1f} × reference",
                   color=ink, loc="left", fontsize=12, pad=10)
    axis.axhline(0, color="#60748e", linewidth=1)
    limit = 0
    for mode, (_, color, line) in styles.items():
        data = row["results"][mode]
        series = np.array(data["coefficients"])@polynomials
        limit = max(limit, np.max(np.abs(series)))
        axis.plot(np.degrees(angle), series, color=color, linestyle=line, linewidth=2)
        locations = [np.degrees(root["theta"]) for root in data["half_turn_roots"]]
        axis.scatter(locations, [0]*len(locations), color=color, edgecolors=ground, s=35, linewidths=1, zorder=3)
    axis.set_ylim(-1.12*limit, 1.12*limit)
    axis.set_xlim(-2, 182)
    axis.set_xticks([0, 45, 90, 135, 180])
    axis.tick_params(axis="both", length=0, colors=muted, labelsize=9)
    axis.grid(axis="x", color="#304159", linewidth=.7)
    for spine in axis.spines.values():
        spine.set_visible(False)

fig.text(.072, .93, "Earlier forcing changes the phase crossings", color=ink, fontsize=22, weight="bold")
fig.text(.072, .86, "Signed third harmonic with the same linear wave at the matching clock", color=muted, fontsize=12)
fig.text(.54, .127, "Phase in degrees · separate vertical scales", color=muted, fontsize=11, ha="center")
for left, (label,color,_) in zip((.24,.56), styles.values(), strict=True):
    fig.text(left, .052, "●  " + label, color=color, fontsize=11)
fig.savefig(ROOT/"cubic-phase-history.png", dpi=170, facecolor=ground)
