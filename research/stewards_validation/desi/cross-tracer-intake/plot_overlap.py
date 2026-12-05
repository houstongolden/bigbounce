"""Show the overlap sample represented in this development realization."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent
rows = list(json.loads((HERE / "qso-overlap-results.json").read_text())["receipts"].items())
fig, ax = plt.subplots(figsize=(9.5, 4.5))
fig.subplots_adjust(left=.27, right=.95, top=.68, bottom=.24)
fig.text(.09, .91, "How much of the quasar sample overlaps the LRG redshifts?",
         fontsize=17, weight="bold", color="#162d42")
fig.text(.09, .83, "Released EZmock mock 1 · Overlap 0.8 < z < 1.1 · Standard released weights",
         fontsize=10.5, color="#465d74")
for i, (_, row) in enumerate(rows):
    a, b = row["data_weight_fraction_in_overlap"], row["random_weight_fraction_in_overlap"]
    ax.plot([a, b], [i, i], color="#7e92a8", alpha=.6)
    ax.scatter(a, i, color="#20736d", s=50, label="Tracer weight" if i == 0 else None)
    ax.scatter(b, i, facecolor="white", edgecolor="#92634b", s=54, label="Random weight" if i == 0 else None)
    ax.text(max(a, b)+.00017, i, f"{a:.2%}", va="center", fontsize=10, color="#20736d")
ax.set_yticks(range(len(rows)), [name.replace("_", " · ") for name, _ in rows])
ax.set_ylim(3.55,-.55)
ax.set_xlim(.165, .1715)
ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=1))
ax.spines[:].set_visible(False)
ax.tick_params(axis="both", length=0, pad=8)
ax.set_xlabel("Fraction of weight within the QSO analysis range 0.8 < z < 2.1")
ax.legend(loc="lower left", bbox_to_anchor=(-.02,-.55), frameon=False, ncol=2)
fig.savefig(HERE / "qso-overlap.png", dpi=180, facecolor="white")
