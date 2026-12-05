"""Plot thermal sensitivity at the three measured wave numbers."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "results.json").read_text())
q = np.array(data["q"])
results = data["results"]
fig, (shape, gain) = plt.subplots(
    2, 1, sharex=True, figsize=(8, 6.4), gridspec_kw={"height_ratios": [1.65, 1]}
)
fig.subplots_adjust(left=.17, right=.95, top=.80, bottom=.13, hspace=.24)
fig.text(.17, .93, "Temperature-dependent curvaton decay", fontsize=19, weight="bold", color="#172536")
fig.text(.17, .885, "Fixed final expansion and equal linear large-scale scalar normalization",
         fontsize=10.5, color="#48586d")

colors = {"constant": "#176b6c", "thermal": "#aa4b35"}
for name, marker, style in (("constant", "o", "-"), ("thermal", "s", "--")):
    values = results[name]["envelope_per_large_scale_zeta"]
    shape.loglog(q, values, marker=marker, linestyle=style, color=colors[name],
                 label=name.title() + " rate", markersize=4.5)
shape.set_ylabel(r"Normalized acoustic norm $E/|\zeta_0|$")
shape.legend(frameon=False, loc="upper right")
ratio = np.array(results["thermal"]["envelope_per_large_scale_zeta"]) / (
    np.array(results["constant"]["envelope_per_large_scale_zeta"])
)
increase = 100*(ratio-1)
gain.semilogx(q, increase, "o-", lw=1.4, markersize=4.5, color=colors["thermal"])
gain.set_ylim(0, 7)
gain.set_ylabel("Thermal increase (%)")
gain.set_xlabel("Dimensionless wave number q")
gain.set_xticks(q, ["0.0003", "0.00949", "0.03"])
for ax in (shape, gain):
    ax.spines[["right", "top"]].set_visible(False)
    ax.grid(axis="y", alpha=.16)
fig.savefig(HERE / "thermal-comparison.png", dpi=190, facecolor="white")
