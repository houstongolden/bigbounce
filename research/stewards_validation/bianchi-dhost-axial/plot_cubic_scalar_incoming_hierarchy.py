"""Plot scalar-mode growth and the finite-past caps that preserve the zero count."""

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt


def draw(results, output):
    figure, (growth, cap) = plt.subplots(1, 2, figsize=(9.2, 4), constrained_layout=True)
    figure.suptitle("Free scalar modes grow relative to the squared incoming wave", x=.02, ha="left",
                    fontsize=14, weight="bold")
    slices = results[0]["slices"]
    growth.plot([row["clock"] for row in slices], [row["kinetic_growth_estimate"] for row in slices],
                color="#34435a", linestyle="--", label="Kinetic estimate")
    for result, color, marker in zip(results, ("#315d99", "#ac512c"), ("o", "s"), strict=True):
        slices = result["slices"]
        clocks = [row["clock"] for row in slices]
        label = f'Wavenumber ratio {result["factor"]:.2f}'
        growth.scatter(clocks, [row["singular_values"][-1] for row in slices],
                       color=color, marker=marker, facecolors="none")
        cap.plot(clocks, [100*row["sufficient_strict_upper_limit_on_relative_past_cap"] for row in slices],
                 color=color, marker=marker, label=label)
    growth.set_title("Backward growth in the relative norm")
    growth.set_ylabel("Minimum normalized amplification")
    growth.legend(frameon=False, fontsize=8, loc="upper right")
    cap.set_title("Sufficient cap on the free scalar perturbation")
    cap.set_ylabel("Percent of the squared linear envelope")
    cap.legend(frameon=False, fontsize=8, loc="upper right")
    for axis in (growth, cap):
        axis.set_xlabel("Incoming clock")
        axis.spines[["right", "top"]].set_visible(False)
        axis.grid(axis="y", alpha=.22)
        axis.set_axisbelow(True)
    figure.savefig(output, dpi=170, facecolor="white")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    draw([json.loads(path.read_text()) for path in (args.first, args.second)], args.output)
