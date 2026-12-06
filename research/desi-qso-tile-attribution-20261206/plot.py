"""Plot tile-specific QSO placement responses at the two prespecified shells."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(summary, output):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharex=True, sharey=True)
    fig.patch.set_facecolor("#f9faf7")
    palette = ["#17685a", "#4a70ad", "#b06731"]
    labels = ["Fixed LRG", "Native LRG", "LRG random offset"]
    y = np.arange(3)
    for ax, (region, result) in zip(axes, summary["regions"].items(), strict=True):
        ax.set_facecolor("#f9faf7")
        title = "Southern low latitude" if region.endswith("low") else "Southern high latitude"
        ax.set_title(title + f"  ·  k = {result['focus_k']:.5f}", fontsize=12, loc="left", pad=13)
        ax.axvline(0, color="#a3ada8", lw=1)
        terms = result["terms_pp"]
        shell = result["focus_bin"]
        for index, (color, label) in enumerate(zip(palette, labels, strict=True)):
            value = np.asarray(terms["mean"])[index, :, shell]
            error = np.asarray(terms["paired_se"])[index, :, shell]
            ax.errorbar(value, y + (index - 1)*.18, xerr=error, marker="o", ls="none",
                        color=color, capsize=2, ms=6, label=label)
        ax.spines[["top", "left", "right"]].set_visible(False)
        ax.spines["bottom"].set_color("#d6ded9")
        ax.tick_params(axis="both", length=0, labelcolor="#273b34")
        ax.set_xlabel("Percentage points of native regional peak", color="#273b34", fontsize=9)
        ax.grid(axis="x", alpha=.12)
    axes[0].set_yticks(y, ["1 tile", "2 tiles", "3+ tiles"])
    axes[0].invert_yaxis()
    handles, names = axes[0].get_legend_handles_labels()
    fig.legend(handles, names, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(.53, .015))
    fig.suptitle("Quasar placement response by original tile coverage", x=.08, y=.97,
                 ha="left", fontsize=17, color="#163129", fontweight="bold")
    fig.subplots_adjust(left=.12, right=.97, top=.79, bottom=.23, wspace=.2)
    fig.savefig(output, dpi=175, facecolor=fig.get_facecolor())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    plot(json.loads(args.summary.read_text()), args.output)
