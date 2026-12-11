"""Render the pre-entry phase and frequency diagnostic from its archived receipt."""
import json
from pathlib import Path

from matplotlib import pyplot as plt
from matplotlib.ticker import FormatStrFormatter

here = Path(__file__).resolve().parent
data = json.loads((here / "receipt.json").read_text())[1]
curve = data["curve"]
x = [item["factor"] for item in curve]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
fig, axes = plt.subplots(2, 1, figsize=(8.4, 6), dpi=180, sharex=True)
fig.subplots_adjust(left=0.15, right=0.92, bottom=0.17, top=0.82, hspace=0.24)
fig.text(0.15, 0.93, "Before the bounce, a short incoming window",
         fontsize=17, fontweight="bold", color="#14182a")
fig.text(0.15, 0.88, "Axial tensor modes on the frozen BigBounce benchmark",
         fontsize=12, color="#45506a")

annotations = [
    ("maximum", "Maximum frequency\nvariation", "#283c9a", 0.01, data["crossings"]["0.01"], "128×"),
    ("cycles", "Integrated phase\n(cycles)", "#8f365f", 1, data["phase_crossings"]["1"], "422×"),
]
for axis, (key, label, color, guide, crossing, annotation) in zip(axes, annotations):
    axis.set_xscale("log")
    axis.set_yscale("log")
    axis.plot(x, [item[key] for item in curve], color=color, lw=2.5)
    axis.axhline(guide, color="#717b93", ls=(0, (5, 4)), lw=1)
    axis.scatter(crossing["factor"], guide, c=color, edgecolor="white", lw=1.3, s=56, zorder=3)
    axis.annotate(annotation, (crossing["factor"], guide), xytext=(10, 19),
                  textcoords="offset points", color=color, ha="left", fontweight="bold")
    axis.set_ylabel(label, labelpad=12)
    axis.spines[["top", "right"]].set_visible(False)
    axis.grid(axis="y", which="major", color="#e0e4ee")
    axis.set_axisbelow(True)

axes[-1].set_xlim(1, 1600)
axes[-1].set_xticks([1, 10, 100, 1000])
axes[-1].xaxis.set_major_formatter(FormatStrFormatter("%d"))
axes[-1].set_xlabel("Wavenumber relative to the paper's reference mode")
fig.text(0.15, 0.066, r"Frequency variation is $\max |\dot\Omega|/\Omega^2$. The 0.01 guide is descriptive.",
         fontsize=9, color="#45506a")
fig.text(0.15, 0.037, "Short-wavelength modes are formal results with an unverified effective-theory range.",
         fontsize=9, color="#45506a")
fig.savefig(here / "phase-and-frequency.png", facecolor="white")
