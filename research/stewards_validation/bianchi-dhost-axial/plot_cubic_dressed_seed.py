"""Plot the paired-start control for a fixed wavelength and held-out phase."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(baseline, pilot, tight, output):
    clocks = (-6.5, -8.)
    baseline = {row["clock"]: row["total"] for row in baseline
                if row["factor"] == 0.8 and row["theta"] == 1.88}
    pilot = {row["clock"]: row["exit"] for row in pilot}
    tight = {row["clock"]: row["exit"] for row in tight}
    original, dressed, control = [[values[x] for x in clocks] for values in (baseline, tight, pilot)]
    old_gap, new_gap = abs(np.diff(original)[0]), abs(np.diff(dressed)[0])
    solve_difference = max(abs(a-b) for a, b in zip(dressed, control))
    print(f"Old gap {old_gap:.9g}, dressed gap {new_gap:.9g}, max tolerance difference {solve_difference:.9g}")

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.labelcolor": "#202936",
                         "xtick.color": "#394553", "ytick.color": "#394553", "axes.spines.top": False,
                         "axes.spines.right": False, "axes.spines.left": False, "axes.spines.bottom": False})
    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.65), constrained_layout=True)
    old_color, new_color = "#536d8c", "#aa4a2b"
    fig.suptitle("Exit cubic coefficient at a fixed phase", x=0.02, ha="left", fontsize=15, weight="bold")
    positions = np.arange(2)
    left.plot(positions, original, "o-", color=old_color, label="Earlier scalar prescription")
    left.plot(positions, dressed, "o-", color=new_color, label="Dressed tensor seed")
    for i, value in enumerate(dressed):
        left.annotate(f"{value:.4f}", (i, value), xytext=(0, 8), textcoords="offset points",
                      color=new_color, ha="center")
    left.set(xlim=(-0.25, 1.25), ylim=(-275, 90), xticks=positions, xticklabels=["−6.5", "−8.0"],
             xlabel="Start clock", ylabel="Exit coefficient")
    left.grid(axis="y", color="#e4e8ee", linewidth=0.8)
    left.set_axisbelow(True)
    left.legend(frameon=False, loc="lower right", fontsize=8)

    labels = ["Earlier scalar\nprescription", "Dressed tensor\nseed"]
    right.bar(positions, [old_gap, new_gap], width=0.45, color=[old_color, new_color], bottom=1e-6)
    for i, gap in enumerate((old_gap, new_gap)):
        right.annotate(f"{gap:.4g}", (i, gap), xytext=(0, 5), textcoords="offset points",
                       ha="center", color=[old_color, new_color][i], weight="bold")
    right.axhline(solve_difference, color="#606065", linewidth=1, linestyle="--",
                  label="Largest change on tightening solver")
    right.set(yscale="log", ylim=(1e-6, 1500), ylabel="Absolute difference between starts",
              xticks=positions, xticklabels=labels)
    right.legend(frameon=False, loc="upper right", fontsize=7.5)
    right.grid(axis="y", color="#e4e8ee", linewidth=0.8)
    right.set_axisbelow(True)
    fig.savefig(output, dpi=170, facecolor="white")


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "pilot", "tight", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    plot(json.loads(args.baseline.read_text()), lines(args.pilot), lines(args.tight), args.output)
