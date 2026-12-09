"""Plot the shell 9 repeat calibration and separate exploratory cap contrast."""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


INK = "#18231f"
MUTED = "#4a5a53"
PAPER = "#f5f4ed"
NORTH = "#234d47"
SOUTH = "#875335"
REFERENCE = "#606b63"


def shell9(path):
    data = json.loads(path.read_text())
    if data["completed_banks"] != 40:
        raise ValueError("Expected exactly forty complete banks")
    estimate = next(row for row in data["shells"] if row["shell"] == 9)
    return (
        estimate["challenger_to_reference_sd_ratio"],
        estimate["sd_ratio_bootstrap_percentile_95"]["interval"],
    )


def draw_interval(axis, point, bounds, height, color):
    low, high = bounds
    if not low < point < high:
        raise ValueError("The point estimate must lie within the displayed interval")
    axis.errorbar(point, height, xerr=[[point - low], [high - point]], fmt="o",
                  color=color, markersize=8, linewidth=2.7, capsize=5, zorder=3)
    axis.text(high + 0.018, height, f"{point:.3f}  [{low:.3f}, {high:.3f}]",
              va="center", color=color, fontweight="medium")


def style_axis(axis, title, ticks, labels, limits, reference, reference_label):
    axis.set_title(title, loc="left", fontweight="semibold", color=INK, pad=24)
    axis.set(xlim=limits, yticks=ticks, yticklabels=labels, facecolor=PAPER)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.spines["bottom"].set_color(REFERENCE)
    axis.tick_params(axis="both", color=REFERENCE, labelcolor=INK)
    axis.tick_params(axis="y", length=0, pad=12)
    axis.axvline(reference, color=REFERENCE, linestyle=(0, (3, 3)), linewidth=1.4)
    axis.text(reference, 0.98, reference_label, transform=axis.get_xaxis_transform(),
              ha="center", va="top", color=MUTED, fontsize=10,
              bbox={"facecolor": PAPER, "edgecolor": "none", "pad": 1})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("north", type=Path)
    parser.add_argument("south", type=Path)
    parser.add_argument("contrast", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    north = shell9(args.north)
    south = shell9(args.south)
    contrast = json.loads(args.contrast.read_text())
    plt.rcParams.update({"font.size": 13, "font.family": "DejaVu Sans", "text.color": INK})
    figure, (upper, lower) = plt.subplots(
        2, 1, figsize=(9, 6), facecolor=PAPER, gridspec_kw={"height_ratios": [1.45, 1]},
    )
    figure.subplots_adjust(left=0.19, right=0.96, top=0.73, bottom=0.155, hspace=0.95)
    figure.text(0.045, 0.90, "DESI shell 9 repeat calibration", fontsize=24, fontweight="semibold")
    figure.text(0.045, 0.84, "Fixed public EZmock 1 · 40 paint banks per cap", color=MUTED)
    style_axis(upper, "Challenger / reference standard deviation", [1, 0], ["North", "South"],
               (0.70, 1.48), 1.05, "1.05 planning benchmark")
    upper.set_ylim(-0.53, 1.75)
    draw_interval(upper, *north, 1, NORTH)
    draw_interval(upper, *south, 0, SOUTH)
    style_axis(lower, "Exploratory North / South contrast", [0], ["Ratio of ratios"],
               (0.82, 1.75), 1.0, "1.00 equality")
    lower.set_ylim(-0.48, 0.88)
    draw_interval(lower, contrast["ratio_of_sd_ratios"], contrast["ratio_percentile_95"], 0, NORTH)
    figure.text(0.045, 0.04, "Points and 95% percentile intervals from resampled paint-bank pairs.",
                color=MUTED, fontsize=11)
    figure.savefig(args.output, dpi=200, facecolor=PAPER, metadata={"Software": "Matplotlib"})


if __name__ == "__main__":
    main()
