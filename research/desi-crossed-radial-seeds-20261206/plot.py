"""Plot the crossed draw estimates and preselected-shell attribution."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(report, output):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.labelcolor": "#203047",
                         "axes.edgecolor": "#bbc7d7", "text.color": "#172941"})
    k = np.asarray(report["k_h_mpc"])
    estimate = np.asarray(report["crossed_mean"])
    var = np.asarray(report["mean_variance_components_signed"])
    sigma = np.sqrt(var[:,3,:].sum(axis=0))
    colors = ["#2c74a5", "#9f4b2e", "#7160a2"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.7), gridspec_kw={"width_ratios": [1.5, 1]})
    left.axhline(0, color="#c0c9d5", lw=0.8, zorder=0)
    left.axvline(k[0], color="#ccd7e4", lw=0.9, zorder=0)
    left.errorbar(k, estimate[3], yerr=sigma, fmt="o-", color="#245c86", capsize=2, label="Crossed mean ± conditional SE")
    left.plot(k, report["first_eight_diagonal_mean"][3], "x", color="#9f4b2e", label="Original eight paired draws")
    left.set(xlabel="Shell k [h Mpc⁻¹]",
             ylabel="Counts − FKP [percentage points of native peak]")
    left.legend(frameon=False, fontsize=8)
    share = var[0,3,0]/var[:,3,0].sum()*100
    left.text(0.97, 0.28, f"QSO draws: {share:.2f}% of MC variance at marked shell",
              transform=left.transAxes, ha="right", fontsize=8, color="#4b6281")
    names = ["QSO-only", "LRG-only", "Interaction"]
    y = np.arange(3)
    right.barh(y, estimate[:3,0], color=colors)
    right.axvline(0, color="#c0c9d5", lw=0.8)
    right.set(yticks=y, yticklabels=names, xlim=(-231,15), xlabel="Mean shift [percentage points]")
    right.invert_yaxis()
    for idx, v in enumerate(estimate[:3,0]):
        if v < -115:
            right.text(v+8, idx, f"{v:.1f}", va="center", ha="left", color="white", fontweight="bold")
        else:
            right.text(v-4, idx, f"{v:.1f}", va="center", ha="right")
    for ax in (left, right):
        ax.spines[["right","top"]].set_visible(False)
    left.set_title("Crossed radial draws", loc="left", fontweight="bold")
    right.set_title("Mean attribution at k = 0.00316", loc="left", fontweight="bold")
    fig.suptitle("The LRG curve drives the shift. QSO draws drive its numerical uncertainty.",
                 x=0.075, ha="left", y=0.94, fontweight="bold", fontsize=13)
    fig.text(0.075, 0.04, "DESI DR1 · SGC high latitude · released mock 1 · 16 draws per tracer · one fixed sky",
             fontsize=8, color="#4b6281")
    fig.subplots_adjust(left=0.09, right=0.97, top=0.82, bottom=0.17, wspace=0.42)
    fig.savefig(output, dpi=180, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    plot(json.loads(args.summary.read_text()), args.output)
