"""Plot the curvature response to moving the classical preparation slice."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import LogFormatterMathtext

here = Path(__file__).resolve().parent
receipt = json.loads((here / "receipt.json").read_text())
record = receipt["methods"]["DOP853"]
turnaround = record["turnaround"]["field"]
rows = record["preparations"]
cuts, curvature = zip(*((row["cut"], row["r3"]) for row in rows), strict=True)
by_cut = {row["cut"]: row["r3"] for row in rows}

fig, ax = plt.subplots(figsize=(8.5, 4.6), layout="constrained")
ax.set_title("Earlier classical preparation changes the cubic signal",
             loc="left", fontsize=15, fontweight="bold", pad=33)
ax.text(0., 1.035, "Same linear tensor wave, different starts for the higher-order response",
        transform=ax.transAxes, fontsize=10, color="#48515F")
ax.axvspan(min(cuts), turnaround, color="#EDEAF5")
ax.text(-.414, 2.5e-3, "Expanding", fontsize=9, color="#48515F")
ax.plot(cuts, curvature, marker="o", color="#174881", lw=2.3, markersize=4)
ax.axhline(rows[-1]["r3_reset"], color="#94501E", linestyle="--", lw=1.4)
ax.text(-.41, 5.6e-6, "Reset at the reference slice", color="#94501E", fontsize=9)
ax.annotate("Earlier turnaround",
            (turnaround, by_cut[turnaround]), xytext=(-.322, .0135),
            arrowprops={"arrowstyle": "-", "color": "#48515F"},
            color="#252D38", fontsize=9)
ax.annotate("Paper's incoming slice", (receipt["entry"], by_cut[receipt["entry"]]),
            xytext=(-.19, 5.2e-3),
            arrowprops={"arrowstyle": "-", "color": "#48515F"},
            fontsize=9)
ax.set(yscale="log", ylim=(3.3e-6, 2.1e-2), xlim=(-.425, -.015),
       xlabel=r"Scalar field at higher-order preparation, $\phi$",
       ylabel=r"Outgoing cubic curvature, $\mathcal{R}_3$")
ax.yaxis.set_major_formatter(LogFormatterMathtext())
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(here / "incoming-window.png", dpi=170, facecolor="white")
