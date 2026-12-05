"""Plot the paired resolution diagnostic from the published JSON receipt."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def quadrupole(series, interval_multiplier):
    mean = 100 * np.array(series["mean_relative_to_native_peak"][1])
    half_width = 100 * interval_multiplier * np.array(series["mc_se_relative_to_native_peak"][1])
    return mean, half_width


def plot(result, output):
    k = np.array(result["k"])
    primary = result["primary"]
    # All displayed cells use the same multiplier recorded by the primary analysis.
    critical = (
        primary["approximate_95_percent_interval"][1] - primary["contrast_percent_native_peak"]
    ) / primary["se_percentage_points"]
    lower, upper = primary["k_bounds"]
    fig, (grid, delta) = plt.subplots(2, 1, figsize=(8.8, 6.4), sharex=True, layout="constrained")

    for ax in (grid, delta):
        ax.axvspan(lower, upper, color="#b7cee0", alpha=.23, linewidth=0)
        ax.axhline(0., color="#768799", linewidth=1.)
        ax.grid(axis="y", alpha=.18, color="#62768c")
        ax.spines[["top", "right"]].set_visible(False)

    grid.set_title("The same DESI mock pairs on two FFT meshes", loc="left", fontweight="bold")
    for mesh, marker, color in ((96, "o", "#235b86"), (128, "s", "#a74729")):
        mean, error = quadrupole(result[f"order_difference_{mesh}"], critical)
        grid.errorbar(k, mean, yerr=error, fmt=marker+"-", color=color, markersize=4,
                      linewidth=1.15, capsize=2.5, label=f"{mesh}³ mesh")
    grid.legend(frameon=False, loc="best")
    grid.set_ylabel("Order difference (% of native peak)")

    mean, error = quadrupole(result["paired_change"], critical)
    delta.fill_between((lower, upper), -.01, .01, color="#76ab94", alpha=.24,
                       linewidth=0, label="Primary-bin tolerance")
    delta.errorbar(k, mean, yerr=error, fmt="o-", color="#145d53", markersize=4,
                   linewidth=1.25, capsize=2.5)
    delta.set_title("Paired grid change", loc="left", fontweight="bold", fontsize=11)
    delta.set_ylabel("128³ − 96³ (percentage points)")
    delta.set_xlabel(r"$k$ ($h$ Mpc$^{-1}$)")
    delta.legend(frameon=False, loc="best", fontsize=9)
    fig.savefig(output, dpi=170, facecolor="white", metadata={
        "Title": "Paired DESI development-mock mesh resolution check",
        "Description": "Lines are sampling estimates. Error bars are approximate 95% Monte Carlo intervals."
    })
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path)
    parser.add_argument("output", type=Path)
    options = parser.parse_args()
    plot(json.loads(options.result.read_text()), options.output)
