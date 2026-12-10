"""Plot the complete-state restart and cubic boundary response."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

root = Path(__file__).resolve().parent
result = json.loads((root / "tensor-state-transport.json").read_text())["methods"]["DOP853"]
fig, (restart, response) = plt.subplots(1, 2, figsize=(10.4, 3.9), layout="constrained")
blue, orange = "#256485", "#a64322"

full = [result["curvature"], *(cut["curvature"] for cut in result["cuts"])]
restart.semilogy(range(3), full, color=blue, marker="o", label="Full state")
restart.semilogy([2], [result["reset_curvature"]], color=orange, marker="s",
                 label="Higher orders reset")
restart.set_xticks(range(3), ["Continuous", "Restart at −0.08", "Restart at g = 1"])
restart.set_ylim(1.8e-6, 5e-3)
restart.set_ylabel("Outgoing curvature coefficient")
restart.set_title("The restart preserves the full-state result", loc="left", fontsize=11)
restart.legend(loc="center left", frameon=False)

start = result["curvature"]
gain = result["gain_per_initial_a3"]
null = result["cancelling_initial_a3"]
bounds = [1.25 * null, 0]
response.plot(bounds, [start + gain * point for point in bounds], color=blue)
response.scatter([0], [start], color=blue, zorder=3, label="Zero incoming cubic coordinate")
response.scatter([null], [result["cancelled_curvature"]], color=orange,
                 marker="s", zorder=3, label="Tested cancelling coordinate")
response.axhline(0, color="#56636b", linewidth=0.8)
response.set_title("The incoming tensor mode can cancel the harmonic", loc="left", fontsize=11)
response.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x * 1e4:.1f}"))
response.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y * 1e3:.1f}"))
response.set_xlabel("Incoming cubic tensor coordinate (×10⁻⁴)")
response.set_ylabel("Outgoing curvature coefficient (×10⁻³)")
response.legend(loc="upper left", frameon=False, fontsize=8)

for axes in (restart, response):
    axes.spines[["top", "right"]].set_visible(False)
    axes.tick_params(labelsize=9)
fig.savefig(root / "tensor-state-transport.png", dpi=180)
