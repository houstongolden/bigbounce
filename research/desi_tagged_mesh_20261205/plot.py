"""Show signed sampled mesh changes for the tagged quadrupole."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

root = Path(__file__).resolve().parent
result = json.loads((root / "results.json").read_text())
report = json.loads((root / "lrg-qso-native-results.json").read_text())
names = ("North, low latitude", "North, high latitude",
         "South, low latitude", "South, high latitude")
fig, axes = plt.subplots(2, 2, sharex=True, figsize=(8.6, 5.8), dpi=180)
fig.patch.set_facecolor("#fbfaf7")
fig.suptitle("Tagged DESI pairs on the native mesh", x=.115, ha="left",
             color="#152433", fontsize=16, fontweight="bold")
for name, (label, region), ax in zip(names, result["regions"].items(), axes.flat, strict=True):
    k = np.array(report["regions"][label]["spectra"]["qso_lrg"]["k"])
    ax.set_facecolor("#fbfaf7")
    for series, caption, color, marker, dx in (
        ("qso_lrg_mesh_minus_point", "Mesh minus points · QSO first", "#1f5a94", "o", -.00010),
        ("lrg_qso_mesh_minus_point", "Mesh minus points · LRG first", "#176845", "^", 0.),
        ("mesh_ordering_difference", "Difference between mesh orders", "#9e4332", "D", .00010),
    ):
        row = region[series]
        y = np.array(row["mean_relative_to_native_peak"][1])
        se = np.array(row["mc_se_relative_to_native_peak"][1])
        ax.errorbar(k+dx, y, yerr=se, fmt=marker+'-', lw=1, ms=3, color=color, label=caption)
    ax.axhline(0, color="#82909c", linewidth=.8, linestyle="--")
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=2))
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="both", labelsize=8)
    ax.set_title(name, loc="left", fontsize=10, color="#152433")
    ax.grid(axis="y", alpha=.13)
for ax in axes[-1]:
    ax.set_xlabel(r"Wavenumber $k$ ($h$ Mpc$^{-1}$)", fontsize=9)
fig.text(.015, .54, "Share of the corresponding native quadrupole peak",
         va="center", rotation=90, color="#344454", fontsize=9)
legend, labels = axes[0, 0].get_legend_handles_labels()
fig.legend(legend, labels, loc="lower center", bbox_to_anchor=(.53,.058),
           fontsize=8, ncol=3, frameon=False)
fig.text(.115, .032, "Weighted sample of 16 tagged pairs per region. Error bars are one Monte Carlo standard error.",
         color="#344454", fontsize=8)
fig.subplots_adjust(left=.13, right=.972, top=.865, bottom=.22, wspace=.29, hspace=.32)
fig.savefig(root / "desi-tagged-mesh.png", facecolor=fig.get_facecolor())
