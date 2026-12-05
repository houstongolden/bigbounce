"""Plot the two first-point quadrupoles on the same native Fourier bins."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("receipt", type=Path)
parser.add_argument("figure", type=Path)
args = parser.parse_args()
runs = json.loads(args.receipt.read_text())["regions"]
fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.1), sharex=True, layout="constrained")
fig.suptitle("The LRG–QSO quadrupole depends on the first-point line of sight",
             fontsize=15, fontweight="bold", x=.03, ha="left")
for axis, label in zip(axes.flat, ("NGC_low_96", "NGC_high_96", "SGC_low_96", "SGC_high_96")):
    cap, side, _ = label.split("_")
    spectra = runs[label]["spectra"]
    for name, legend, color, dash in (
        ("qso_lrg", "Quasar first", "#126c64", "-"),
        ("lrg_qso", "Galaxy first", "#6a509b", "--"),
    ):
        spectrum = spectra[name]
        y = np.array(spectrum["corrected_real"][1])/1000
        axis.plot(spectrum["k"], y, dash, marker="o", markersize=3.5,
                  linewidth=1.6, color=color, label=legend)
    axis.axhline(0, color="#b0b8c3", linewidth=.8)
    axis.grid(axis="y", alpha=.16)
    axis.spines[["top", "right"]].set_visible(False)
    axis.set_title(f"{'North' if cap == 'NGC' else 'South'} · {side} Galactic latitude", loc="left", fontsize=11)
axes[0, 0].legend(frameon=False, fontsize=9)
fig.supxlabel(r"Wavenumber $k$ ($h\,\mathrm{Mpc}^{-1}$)")
fig.supylabel(r"Cross quadrupole $P_2$ ($10^3\,h^{-3}\,\mathrm{Mpc}^3$)")
fig.savefig(args.figure, dpi=180)
