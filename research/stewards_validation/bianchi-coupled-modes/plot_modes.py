"""Plot scalar anisotropy and normalized scalar–tensor cross-correlation."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import NullLocator, PercentFormatter

here = Path(__file__).parent
records = json.loads((here / "result.json").read_text())["rows"]
x = [r["K_f_over_isotropic_h_f"] for r in records]
fig, panels = plt.subplots(1, 2, figsize=(11, 4.6), facecolor="#101318")
scalar, cross = panels
for axis in panels:
    axis.set_facecolor("#101318")
    axis.set_xscale("log")
    axis.set_xticks(x, ["0.05", "0.10", "0.25", "0.50"])
    axis.xaxis.set_minor_locator(NullLocator())
    axis.tick_params(colors="#acb8c8")
    axis.yaxis.set_major_formatter(PercentFormatter(100))
    axis.grid(axis="y", alpha=.17)
    for spine in axis.spines.values():
        spine.set_visible(False)

for i, label, color in (
    (0, "Across axis", "#79d9c4"),
    (1, "45° to axis", "#d8dbe6"),
    (2, "Along axis", "#ffb085"),
):
    q = [100*(r["result"]["canonical_Q_power_ratio_transverse_oblique_axial"][i]-1) for r in records]
    c = [100*r["result"]["normalized_scalar_plus_correlation_transverse_oblique_axial"][i] for r in records]
    scalar.plot(x, q, "o-", color=color, label=label, markersize=6, linewidth=2)
    cross.plot(x, c, "o-", color=color, markersize=6, linewidth=2)

scalar.set_title("Scalar Q power vs. isotropic", color="#f0f3f8", loc="left", pad=10, fontsize=12)
cross.set_title("Normalized scalar–tensor correlation", color="#f0f3f8", loc="left", pad=10, fontsize=12)
scalar.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
cross.yaxis.set_major_formatter(PercentFormatter(100, decimals=1))
fig.text(.08, .915, "Strong directional power, weak scalar–tensor mixing",
         color="#f0f3f8", fontsize=20, weight="bold")
handles, labels = scalar.get_legend_handles_labels()
fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(.073,.86), frameon=False,
           labelcolor="#d8dbe6", ncol=3, fontsize=10)
fig.text(.50, .055, r"Final physical wavenumber divided by isotropic $|H|$",
         ha="center", color="#d8dbe6", fontsize=11)
fig.subplots_adjust(left=.085, right=.97, top=.69, bottom=.17, wspace=.32)
fig.savefig(here / "coupled-modes.png", dpi=160, facecolor=fig.get_facecolor())
