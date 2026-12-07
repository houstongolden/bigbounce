"""Plot science and painting-time criteria for the frozen cross-footprint split."""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(receipt, output):
    labels = ("North Galactic Cap", "South Galactic Cap")
    values = list(receipt["footprints"].values())
    colors = ("#2666a2", "#9b4c25")
    symbols = ("o", "s")
    canvas, (chart, time) = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained",
                                        gridspec_kw={"width_ratios": [2.15, 1]})
    x = [1000*k for k in receipt["k_h_mpc"]]
    for label, row, color, symbol in zip(labels, values, colors, symbols, strict=True):
        chart.plot(x, row["se_ratio"], color=color, marker=symbol, label=label, linewidth=2)
    chart.axhline(1.0, color="#8c97a1", linewidth=1)
    chart.axhline(1.05, color="#676f79", linestyle="--", linewidth=1, label="Every-shell ceiling")
    chart.scatter([x[0]], [.95], color="#172a3b", marker="+", s=90, label="First-shell target", zorder=4)
    chart.set_xlabel("Wavenumber (10⁻³ h/Mpc)")
    chart.set_ylabel("Standard error relative to 32/32")
    chart.set_title("Monte Carlo error by shell", fontweight="bold")
    chart.legend(fontsize=9, facecolor="white", edgecolor="none", framealpha=.96)
    chart.grid(axis="y", alpha=.16)
    for i, (row, color, symbol) in enumerate(zip(values, colors, symbols, strict=True)):
        cost = row["relative_paint_time"]
        time.scatter([cost], [i], color=color, marker=symbol, s=65, zorder=3)
        time.annotate(f"{100*cost:.1f}%", (cost, i), xytext=(0,-20), textcoords="offset points",
                      ha="center", color=color)
    time.axvline(1.0, color="#676f79", linestyle="--", linewidth=1)
    time.set_ylim(1.5, -.5)
    time.set_yticks(range(2), ("North", "South"))
    time.set_title("Summed painting time", fontweight="bold")
    time.set_xlabel("Painting time relative to 32/32")
    for ax in (chart, time):
        ax.spines[["top", "right"]].set_visible(False)
    n, m = receipt["allocation"]
    canvas.suptitle(f"DESI development mock 1 · {n} QSO / {m} LRG draws",
                    fontsize=17, fontweight="bold")
    canvas.savefig(output, dpi=165, facecolor="white")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("receipt", type=Path)
    cli.add_argument("figure", type=Path)
    args = cli.parse_args()
    draw(json.loads(args.receipt.read_text()), args.figure)
