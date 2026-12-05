"""Show the effect of using the opposite first-point window for fixed input probes."""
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
receipt = json.loads(args.receipt.read_text())
runs = receipt["regions"]
labels = ["North low (96³)", "North high (96³)", "South low (96³)",
          "South high (96³)", "North low (128³)"]
regions = ["NGC_low_96", "NGC_high_96", "SGC_low_96", "SGC_high_96", "NGC_low_128"]

fig, (flat, mixed) = plt.subplots(1, 2, figsize=(10, 5.2), layout="constrained")
fig.suptitle("Using the opposite LRG–QSO window changes the prediction",
             fontsize=15, fontweight="bold")
positions = np.arange(len(regions))
fraction = []
for key in regions:
    first, second = (np.array(runs[key]["orders"][name]["prediction_flat"])
                     for name in ("qso_lrg", "lrg_qso"))
    fraction.append(np.max(np.abs(first[1]-second[1])) /
                    np.max(np.abs([first[0], second[0]])))
flat.barh(positions, 100*np.array(fraction), height=.44, color="#6a509b")
flat.set(title="Flat monopole input", xlabel="Quadrupole change / peak monopole (%)",
         yticks=positions, yticklabels=labels)
mixed_values = 100*np.array([runs[key]["probe_output_peak_relative_gap"]["mixed"] for key in regions])
mixed.barh(positions-.14, mixed_values[:, 0], height=.25, color="#126c64", label="Monopole")
mixed.barh(positions+.14, mixed_values[:, 1], height=.25, color="#6a509b", label="Quadrupole")
mixed.set(title="Mixed even input", xlabel="Change / peak of the same multipole (%)",
          yticks=positions, yticklabels=labels)
mixed.legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, -.18), ncols=2, fontsize=9)
for axis in (flat, mixed):
    axis.invert_yaxis()
    axis.grid(axis="x", alpha=.16)
    axis.spines[["top", "right"]].set_visible(False)
    axis.set_axisbelow(True)
fig.savefig(args.figure, dpi=180)
