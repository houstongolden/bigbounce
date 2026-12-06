"""Draw matched placement shifts and mesh differences on fixed peak scales."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt


def plot(summary, output):
    fig, axes = plt.subplots(2, 4, figsize=(13.0, 6.7), sharex=True)
    fig.subplots_adjust(left=.085, right=.98, bottom=.115, top=.82, hspace=.18, wspace=.18)
    fig.suptitle("Does DESI random-placement sensitivity survive a finer mesh?",
                 y=.98, fontsize=16, weight="bold")
    fig.supxlabel("Output k (h/Mpc) · Same eight permutations per region · Public FFA mock 1", y=.027)
    sites = ("North low", "North high", "South low", "South high")
    mesh_styles = (("96", "#163753", "-"), ("128", "#bd582a", "--"), ("192", "#638e6c", ":"))
    pair_styles = (("128-96", "#bd582a", "-"), ("192-128", "#638e6c", "--"), ("192-96", "#163753", ":"))
    upper_limit = 110 * max(
        row["amplitude"][size]["both"]["peak_rms"]
        for row in summary["regions"].values() for size, _, _ in mesh_styles
    )
    paired_limit = 110 * max(summary["tolerance"], *(x["maximum"] for x in summary["aggregate"].values()))
    handles_top, handles_bottom = [], []
    for i, (title, (_, row)) in enumerate(zip(sites, summary["regions"].items(), strict=True)):
        top, bottom = axes[:, i]
        top.set_title(title, loc="left", fontsize=11, weight="bold")
        k = row["k"]
        for size, color, dash in mesh_styles:
            line, = top.plot(k, [100*x for x in row["amplitude"][size]["both"]["rms_by_bin"]],
                             color=color, linestyle=dash, linewidth=1.8, label=f"{size}³")
            if i == 0:
                handles_top.append(line)
        for pair, color, dash in pair_styles:
            values = row["paired"][pair]["both"]["maxima_by_bin"]
            label = pair.replace("-", " − ")
            line, = bottom.plot(k, [100*x for x in values], color=color, linestyle=dash,
                                linewidth=1.8, label=label)
            if i == 0:
                handles_bottom.append(line)
        threshold = bottom.axhline(100*summary["tolerance"], linewidth=1.1, color="#555",
                                   linestyle="--", label="0.5-point criterion")
        if i == 0:
            handles_bottom.append(threshold)
        top.set_ylim(0, upper_limit)
        bottom.set_ylim(0, paired_limit)
        for ax in (top,bottom):
            ax.spines[["top","right"]].set_visible(False)
            ax.grid(axis="y", alpha=.18)
        if i:
            top.tick_params(labelleft=False)
            bottom.tick_params(labelleft=False)
    axes[0,0].set_ylabel("Placement RMS\n(% of 96³ peak)")
    axes[1,0].set_ylabel("Largest paired mesh drift\n(% of 96³ peak)")
    fig.legend(handles=handles_top, loc="upper center", bbox_to_anchor=(.29,.925), ncols=3,
               frameon=False, title="Placement RMS")
    fig.legend(handles=handles_bottom, loc="upper center", bbox_to_anchor=(.73,.925), ncols=4,
               frameon=False, title="Paired mesh drift")
    fig.savefig(output, dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    plot(json.loads(args.summary.read_text()), args.output)
