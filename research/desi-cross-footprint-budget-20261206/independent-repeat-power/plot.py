"""Plot the footprint and shell that determine the Gaussian planning workload."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np

root = Path(__file__).parent
result = json.loads((root / "result.json").read_text())
fig, ax = plt.subplots(figsize=(10, 5.3), layout="constrained")
x = np.arange(1, 10)
for footprint, offset, color, label in (
    ("NGC", -.18, "#1f6487", "North"), ("SGC", .18, "#b35429", "South"),
):
    values = [d["joint_80_bound_pairs"] for d in result["pilot"] if d["footprint"] == footprint]
    ax.bar(x + offset, values, width=.34, label=label, color=color)
ax.annotate("615 pairs", (9.18, 615), xytext=(8.45, 676), ha="left", fontsize=12,
            arrowprops={"arrowstyle": "-", "color": "#52525b"})
ax.set_title("South shell 9 sets the DESI repeat-paint workload", loc="left", fontsize=17, pad=15)
ax.set(xlabel="DESI shell (1 uses the 0.95 ceiling, 2–9 use 1.05)",
       ylabel="North–South repeat pairs needed", ylim=(0, 725), xticks=x)
ax.yaxis.set_major_locator(MaxNLocator(5, integer=True))
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="upper left", frameon=False, ncol=2)
fig.savefig(root / "repeat-paint-power.png", dpi=155)
