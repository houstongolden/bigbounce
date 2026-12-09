"""Plot the solid-angle results from the frozen geometry receipt."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter

here = Path(__file__).parent
results = json.loads((here / "result.json").read_text())
keys = ("slow_axisymmetric", "maximal_span", "fast_axisymmetric")
labels = (r"$(-2,1,1)$", r"$(-\sqrt{3},0,\sqrt{3})$", r"$(-1,-1,2)$")
values = [results["uniform_comoving_direction"][key]["solid_angle_fraction"] for key in keys]
fig, ax = plt.subplots(figsize=(8.8, 4.1), facecolor="#101318")
ax.set_facecolor("#101318")
ax.barh(range(3), [1] * 3, color="#202631", height=.45)
ax.barh(range(3), values, color="#77d3c0", height=.45)
ax.set_yticks(range(3), labels, color="#e1e7ef", fontsize=13)
ax.invert_yaxis()
ax.set_xlim(0, 1)
ax.set_xticks([0, .25, .5, .75, 1])
ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
ax.tick_params(axis="x", colors="#a8b5c5", length=0, pad=10)
ax.tick_params(axis="y", length=0, pad=12)
for spine in ax.spines.values():
    spine.set_visible(False)
for position, value in enumerate(values):
    ax.text(value + .024, position, f"{value:.2%}", va="center", color="#e1e7ef", fontsize=12, weight="bold")
fig.text(.07, .91, "Which directions span a factor of 2,000?", color="#f0f3f8", fontsize=21, weight="bold")
fig.text(.07, .835, "Fraction of initial solid angle for each Bianchi I shear shape", color="#a8b5c5", fontsize=12)
fig.text(.07, .065, r"Geometric crossing  ·  $w=-0.0029$  ·  initial shear ratio $10^{-22}$  ·  1% final shear cap",
         color="#a8b5c5", fontsize=10)
fig.subplots_adjust(left=.22, right=.96, top=.76, bottom=.21)
fig.savefig(here / "oblique-crossing.png", dpi=160, facecolor=fig.get_facecolor())
