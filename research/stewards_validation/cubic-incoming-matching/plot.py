"""Draw the ranges of local endpoint projections from the checked receipt."""
import json
from pathlib import Path

from matplotlib import pyplot as plt
from matplotlib.ticker import FormatStrFormatter

here = Path(__file__).resolve().parent
receipt = json.loads((here / "receipt.json").read_text())
data = next(row for row in receipt if row["method"] == "Radau" and row["field_derivative_step"] == 0.0004)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
fig, ax = plt.subplots(figsize=(8.4, 5.5), dpi=180)
fig.subplots_adjust(left=0.15, right=0.92, bottom=0.18, top=0.78)
fig.text(0.15, 0.92, "Endpoint choice changes tensor-mode mixing",
         fontsize=15, fontweight="bold", color="#14182a")
fig.text(0.15, 0.86, "Frozen BigBounce axial tensor benchmark · three starting slices",
         fontsize=11.5, color="#45506a")
for order, color, label, marker in [
    (0, "#283c9a", "Order zero", "o"), (2, "#8f365f", "Order two", "s")
]:
    modes = []
    for row in data["modes"].values():
        values = [m["abs_beta_squared"] for m in row["matches"]
                  if m["order"] == order and m["status"] == "computed"]
        if values:
            modes.append((row["ratio"], min(values), max(values)))
    x, low, high = zip(*sorted(modes))
    mid = [(a*b)**0.5 for a, b in zip(low, high)]
    ax.errorbar(x, mid, yerr=[[m-a for m, a in zip(mid, low)], [b-m for m, b in zip(mid, high)]],
                color=color, fmt=marker, markeredgecolor="white", markersize=7, capsize=3, label=label)

ax.set(xscale="log", yscale="log", xlim=(0.85, 620), ylim=(7e-13, 0.22),
       xlabel="Wavenumber relative to the paper's reference mode", ylabel=r"Endpoint projection $|\beta|^2$")
ax.set_xticks([1, 10, 100, 400])
ax.xaxis.set_major_formatter(FormatStrFormatter("%d"))
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", which="major", color="#e0e4ee")
ax.set_axisbelow(True)
ax.legend(frameon=False, loc="lower left")
fig.text(0.15, 0.065, "Markers show geometric midpoints of the three-start ranges.",
         fontsize=9, color="#45506a")
fig.text(0.15, 0.035, "Order two has no positive endpoint frequency at the reference mode.",
         fontsize=9, color="#45506a")
fig.savefig(here / "endpoint-mixing.png", facecolor="white")
