"""Render the prespecified paired grid comparison from an intact completed run."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import MaxNLocator


def load(path, draws):
    result = json.loads(path.read_text())
    if result["draws"] != draws or result["region"] != "SGC_low":
        raise ValueError("Unexpected sample or selection")
    primary = result["primary"]
    if primary["k_bounds"] != [.018, .020]:
        raise ValueError("Unexpected primary Fourier bin")
    mean = primary["contrast_percent_native_peak"]
    low, high = primary["approximate_95_percent_interval"]
    if not low < mean < high:
        raise ValueError("Interval does not enclose the estimate")
    return mean, low, high


def render(pilot, confirmation, output):
    fig, ax = plt.subplots(figsize=(9, 3.8), layout="constrained")
    ax.axvspan(-.01, .01, color="#daebe8", zorder=0, label="Prespecified numerical tolerance")
    ax.axvline(0, color="#59676b", linestyle=":", linewidth=1.35, zorder=1)
    for y, (mean, lo, hi), color in [(1, pilot, "#586671"), (0, confirmation, "#007780")]:
        ax.errorbar(mean, y, xerr=[[mean-lo], [hi-mean]], fmt="o", color=color,
                    capsize=5, markersize=7, elinewidth=2.1, zorder=2)

    bound = max(.0125, abs(pilot[1]), abs(pilot[2]), abs(confirmation[1]), abs(confirmation[2]))
    ax.set_xlim(-1.1 * bound, 1.1 * bound)
    ax.xaxis.set_major_locator(MaxNLocator(7))
    ax.set_ylim(-.55, 1.55)
    ax.set_yticks([0, 1], ["Follow-up · 647 draws", "Pilot · 128 draws"])
    ax.set_xlabel("128³ − 96³ grid change (percentage points of fixed 96³ peak)", labelpad=10)
    ax.set_title("DESI development mock 1 · 0.018–0.020 h/Mpc", loc="left", pad=13, fontweight="bold")
    ax.legend(loc="upper left", bbox_to_anchor=(0, -.28), frameon=False)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.savefig(output, dpi=180, facecolor="white", metadata={"Software": "BigBounce · Matplotlib"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("pilot", "confirmation", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    render(load(args.pilot, 128), load(args.confirmation, 647), args.output)
