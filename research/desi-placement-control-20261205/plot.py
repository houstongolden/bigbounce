"""Plot conditional cross-power shifts across the release's four analysis regions."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt


def plot(summary, output):
    fig, axes = plt.subplots(2, 2, figsize=(10.3, 6.4), sharex=True, sharey=True)
    fig.subplots_adjust(left=.105, right=.978, bottom=.11, top=.83, hspace=.25, wspace=.10)
    fig.suptitle("Sensitivity of DESI mock cross-power to random tuple placement",
                 fontsize=15, weight="bold", y=.982)
    fig.supxlabel("Output k (h/Mpc) · 8 paired permutations per region · FFA development mock 1", y=.021)
    fig.supylabel("Change (% of each region’s original peak |P₀|)", x=.022)
    handles = []
    for ax, (label, row) in zip(axes.ravel(), summary.items()):
        cap, side, _ = label.split("_")
        title = "North" if cap == "NGC" else "South"
        ax.set_title(f"{title}, {side} latitude", loc="left", fontsize=12, weight="bold")
        k = row["k"]
        maximum, = ax.plot(k, [x * 100 for x in row["draw_maxima"]], color="#426e96",
                           marker="o", markersize=3, linewidth=1.3, label="Maximum absolute shift")
        rms, = ax.plot(k, [x * 100 for x in row["both_rms"]], color="#0c2539",
                       marker="o", markersize=3, linewidth=1.6, label="RMS shift")
        interaction, = ax.plot(k, [x * 100 for x in row["interaction_rms"]], color="#b44b26",
                               linestyle="--", linewidth=1.4, label="Interaction RMS")
        handles = [maximum, rms, interaction]
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=.2)
    upper_limit = 110 * max(row["absolute_peak"] for row in summary.values())
    axes[0, 0].set_ylim(0., upper_limit)
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(.5, .935), ncols=3, frameon=False)
    fig.savefig(output, dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    plot(json.loads(args.summary.read_text()), args.output)
