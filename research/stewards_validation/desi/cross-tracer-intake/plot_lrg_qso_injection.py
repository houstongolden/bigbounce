"""Show paired quadrupole recovery and the cost of swapping windows."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("receipt", type=Path)
p.add_argument("figure", type=Path)
args = p.parse_args()
data = json.loads(args.receipt.read_text())
fig, (left, right) = plt.subplots(1,2,figsize=(9.9,4.6),layout="constrained")
fig.suptitle("An independent sky injection tests the LRG–QSO window",
             fontsize=15, fontweight="bold")
left.errorbar(data["k"],data["paired_mean_difference"][1],
              yerr=data["paired_difference_standard_error"][1],
              fmt="o",ms=4,color="#126c64",capsize=2,label="96 paired skies ± 1 SE")
left.plot(data["k"],data["paired_expected_difference"][1],
          color="#55468d",label="Exact grid prediction")
left.axhline(0,color="#b0b8c3",linewidth=.8)
left.set(title="Quasar-first minus galaxy-first", xlabel=r"$k$ ($h\,\mathrm{Mpc}^{-1}$)",
         ylabel=r"$\Delta P_2$ ($h^{-3}\,\mathrm{Mpc}^{3}$)")
left.legend(frameon=False,fontsize=8)
positions=np.arange(2)
for j,(key,label,color) in enumerate(
    (("matched","Matched window","#126c64"),("swapped","Swapped window","#6a509b"))
):
    bars=[data["orders"][order]["exact_grid_residual_rms"][key][1] for order in ("qso_lrg","lrg_qso")]
    artist=right.barh(positions+(j-.5)*.29,bars,height=.25,color=color,label=label)
    right.bar_label(artist,fmt="%.1f",padding=3,fontsize=8)
right.set_xlim(0,83)
right.set(title="Error against the exact grid expectation",
          xlabel=r"Quadrupole RMS error ($h^{-3}\,\mathrm{Mpc}^{3}$)",
          yticks=positions,yticklabels=["Quasar first","Galaxy first"])
right.invert_yaxis()
right.legend(frameon=False,fontsize=8,loc="center right")
for axis in (left,right):
    axis.grid(axis="y" if axis is left else "x",alpha=.16)
    axis.spines[["top","right"]].set_visible(False)
    axis.set_axisbelow(True)
fig.savefig(args.figure,dpi=180)
