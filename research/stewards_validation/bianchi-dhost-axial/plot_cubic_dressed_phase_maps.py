"""Plot the paired phase fits and their small signed differences."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from summarize_cubic_exterior_boundary import values


def draw(previous, reports, output):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.labelcolor": "#243044", "xtick.color": "#36465a", "ytick.color": "#36465a"})
    fig, axes = plt.subplots(2, len(reports), figsize=(5.4 * len(reports), 6.0), squeeze=False,
                            sharex="col", gridspec_kw={"height_ratios": [2.1, 1]}, constrained_layout=True)
    fig.suptitle("Dressed tensor seed across a half-turn of phase", x=0.02, ha="left", weight="bold", fontsize=15)
    theta = np.linspace(0., np.pi, 1601)
    degrees = np.degrees(theta)
    before, after = "#7d8da3", "#a34429"
    for column, report in enumerate(reports):
        top, bottom = axes[:, column]
        factor = report["factor"]
        first, second = report["maps"]
        previous_maps = [row for row in previous["maps"] if row["factor"] == factor and row["name"] == "resonant"]
        for i, row in enumerate(previous_maps):
            top.plot(degrees, values(row["basis"], theta), [":", "--"][i], color=before,
                     label=f"Earlier scalar, {row['clock']:g}")
        for i, row in enumerate((first, second)):
            top.plot(degrees, values(row["basis"], theta), ["-", "--"][i], color=after,
                     linewidth=1.5, label=f"Dressed, {row['clock']:g}")
            top.scatter(np.degrees(row["held_out_phase"]), row["held_out_direct"], marker="D", s=20,
                        facecolor="white", edgecolor=after, zorder=3)
        for root in second["roots"]:
            top.scatter(np.degrees(root), 0, s=25, color=after, zorder=3)
        top.axhline(0., color="#b9c0c9", linewidth=0.75, zorder=0)
        top.set(title=f"Wavenumber ratio {factor:.2f}", ylabel="Exit cubic coefficient")
        if column == 0:
            top.legend(frameon=False, loc="best", fontsize=8, ncol=2)
        difference = np.array(second["basis"]) - first["basis"]
        bottom.plot(degrees, values(difference, theta), color=after, linewidth=1.7)
        bottom.axhline(0., color="#a7afb8", linewidth=0.75, zorder=0)
        bottom.set(xlim=(0, 180), xticks=(0, 45, 90, 135, 180), xlabel="Phase (degrees)",
                   ylabel="Dressed exit at −8\nminus dressed exit at −6.5")
        for ax in (top, bottom):
            ax.set_axisbelow(True)
            ax.grid(axis="y", alpha=.3)
    fig.savefig(output, dpi=170, facecolor="white")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("reports", type=Path, nargs="+")
    args = parser.parse_args()
    draw(json.loads(args.previous.read_text()), [json.loads(p.read_text()) for p in args.reports], args.output)
