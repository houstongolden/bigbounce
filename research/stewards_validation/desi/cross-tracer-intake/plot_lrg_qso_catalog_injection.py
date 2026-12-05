"""Show peak-normalized errors when injecting plane waves on the grid."""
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
regions = json.loads(args.receipt.read_text())["regions"]
all_main = [row for key,row in regions.items() if key.endswith("_96")]
north = regions["NGC_low_96"]
fine = regions["NGC_low_128"]
k = [wave["k_in"] for wave in north["waves"]]

fig, axes = plt.subplots(1,2,figsize=(9.6,4.9),layout="constrained")
fig.suptitle("Injecting at catalog positions changes the DESI response",
             fontsize=15, fontweight="bold")
for ell, axis in enumerate(axes):
    for label, title, color in (
        ("grid_relative_error", "Compensate after injection", "#126c64"),
        ("window_relative_error", "Compensate before injection", "#6a509b"),
    ):
        def regional(row):
            return np.array([wave[label] for wave in row["waves"]])[:,:,ell].max(axis=1)*100
        envelope = np.array([regional(region) for region in all_main])
        axis.fill_between(k,envelope.min(axis=0),envelope.max(axis=0),color=color,alpha=.12)
        axis.plot(k,regional(north),"o-",color=color,label=title,ms=4)
        axis.plot(k,regional(fine),"o--",color=color,ms=3)
    axis.set(title=("Monopole","Quadrupole")[ell], xlabel=r"Injected $k$ ($h\,\mathrm{Mpc}^{-1}$)")
    axis.set_yscale("log")
    axis.grid(axis="y",alpha=.16)
    axis.spines[["top","right"]].set_visible(False)
axes[0].set_ylabel("Peak-relative error (%) · log scale")
axes[0].legend(frameon=False,fontsize=8,loc="center left")
fig.supxlabel("Shading: four regions at 96³ · Solid: north low at 96³ · Dashed: north low at 128³",
              fontsize=9)
fig.savefig(args.figure,dpi=180)
