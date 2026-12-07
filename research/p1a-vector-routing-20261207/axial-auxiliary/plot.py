"""Plot the exact massless potential at the cutoff-ceiling benchmarks."""
from math import pi
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

output = Path(__file__).with_name("temporal-potential.png")
x = np.linspace(0, 3.2, 700)
colors = ("#376389", "#16806a", "#a35320")
fig, axis = plt.subplots(figsize=(8, 4.5), layout="constrained")
axis.axvspan(1, x[-1], color="#f0ece6", zorder=0)
for count, color in zip((1, 3, 9), colors):
    r = count/pi
    loop = np.where(x <= 1, r*x**4/2, 2*r*x - 1.5*r)
    axis.plot(x, x*x-loop, color=color, linewidth=2.4, label="1 Dirac copy" if count == 1 else f"{count} Dirac copies")
axis.axhline(0, color="#687a86", linewidth=.7)
axis.legend(frameon=False, loc="upper left")
r = 9/pi
axis.scatter([r], [r*(1.5-r)], color=colors[-1], zorder=3)
axis.annotate(r"Formal minimum at $|b|/\Lambda=9/\pi$",
              (r, r*(1.5-r)), xytext=(1.48, -1.60), color=colors[-1],
              arrowprops={"arrowstyle":"->", "color":colors[-1]})
axis.text(1.08, 7.5, "Above the cutoff", color="#695d50")
axis.set(xlim=(0, 3.2), ylim=(-4.4, 9.2), xlabel=r"Temporal axial field $|b|/\Lambda$",
         ylabel=r"Potential difference $4C[U(b)-U(0)]/\Lambda^2$")
axis.set_title("The massless temporal axial potential", loc="left",
               fontsize=17, fontweight="bold", pad=14)
for side in ("top", "right"):
    axis.spines[side].set_visible(False)
fig.savefig(output, dpi=180, facecolor="white")
