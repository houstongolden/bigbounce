"""Plot the most influential possible removal at each count."""
import argparse
import json

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("summary")
parser.add_argument("figure")
args = parser.parse_args()
with open(args.summary) as source:
    rows = json.load(source)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
fig, ax = plt.subplots(figsize=(9.2, 5.8), facecolor="#f6f8fa")
ax.set_facecolor("#f6f8fa")
for key, color, label in [
    ("SGC_low", "#235f88", "Southern low latitude"),
    ("SGC_high", "#a45134", "Southern high latitude"),
]:
    record = rows[key]
    envelope = record["exploratory_multi_pair_envelope"]
    ratios = envelope["worst_signed_retained_fraction_by_removed_count"]
    x = np.arange(len(ratios)) / record["mode_pairs"]
    ax.plot(x, ratios, lw=2.7, color=color, label=label)
    index = envelope["first_below_half"]
    ax.scatter([x[index]], [ratios[index]], color=color, zorder=4, s=42)
ax.axhline(.5, linestyle="--", color="#657487", linewidth=1)
ax.set(xlim=(0, .36), ylim=(0, 1.06), xlabel="Share of conjugate mode pairs removed",
       ylabel="Smallest retained fraction of the signed response")
ax.xaxis.set_major_formatter(PercentFormatter(1))
ax.yaxis.set_major_formatter(PercentFormatter(1))
ax.tick_params(axis="both", length=0, pad=7, colors="#304458")
ax.spines[["top", "right", "left"]].set_visible(False)
ax.spines["bottom"].set_color("#b9c6d0")
ax.grid(axis="y", alpha=.18)
ax.legend(loc="upper right", frameon=False)
fig.text(.1, .94, "The low-latitude response spans many Fourier modes",
         fontsize=17, weight="bold", color="#152c40")
fig.text(.1, .89, "Worst-case removal at each count in public DESI mock 1", color="#304458")
fig.subplots_adjust(left=.12, right=.96, top=.84, bottom=.15)
fig.savefig(args.figure, dpi=185, facecolor=fig.get_facecolor())
