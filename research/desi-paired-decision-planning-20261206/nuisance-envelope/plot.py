"""Compare matched-pair planning power for the primary discordance scenario."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

root = Path(__file__).parent
receipt = json.loads((root / "result.json").read_text())["results"]
sizes = list(map(int, receipt))
fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.5), sharey=True, layout="constrained")
fig.patch.set_facecolor("#fcfaf5")
for ax, margin in zip(axes, ("0.01", "0.02"), strict=True):
    ax.set_facecolor("#fcfaf5")
    rows = [next(row for row in receipt[str(n)][margin]["scenarios"] if row["q"] == .05 and row["delta"] == 0) for n in sizes]
    ax.plot(sizes, [row["unconditional"] for row in rows], marker="o", color="#226b6d", linewidth=2, label="Global exact calibration")
    ax.plot(sizes, [row["prior_confidence_construction"] for row in rows], marker="s", linestyle="--", color="#8c5f43", linewidth=2, label="Conservative confidence band")
    ax.set_xscale("log")
    ax.set_xticks(sizes, [f"{n:,}" for n in sizes])
    ax.xaxis.set_minor_formatter(ticker.NullFormatter())
    ax.yaxis.set_major_formatter(ticker.PercentFormatter(1.))
    ax.set_title(f"{int(float(margin) * 100)}-point equivalence margin", loc="left", fontsize=13)
    ax.set_xlabel("Independent matched mock pairs")
    ax.grid(axis="y", linestyle=":", alpha=.4)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0)
    ax.set_ylim(-.025, 1.05)
axes[0].set_ylabel("Chance of certifying equivalence")
axes[0].legend(loc="upper left", frameon=False, fontsize=9)
fig.suptitle("DESI paired-equivalence planning with 5% disagreement and equal rates", weight="bold", fontsize=14)
fig.savefig(root / "paired-equivalence-envelope.png", dpi=180)
