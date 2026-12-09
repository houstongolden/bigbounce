"""Plot exact planning probabilities for the illustrative 5% discordance cell."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

root = Path(__file__).parent
receipt = json.loads((root / "result.json").read_text())
sizes = receipt["sizes"]
scenarios = [next(row for row in receipt["results"][str(n)]["scenarios"] if row["discordance"] == .05) for n in sizes]
fig, ax = plt.subplots(figsize=(8.7, 4.7), layout="constrained")
fig.patch.set_facecolor("#fcfaf5")
ax.set_facecolor("#fcfaf5")
for margin, color, marker in ((.01, "#805e46", "D"), (.02, "#226b6d", "s")):
    probability = [next(item["probability"] for item in row["equivalence"] if item["margin"] == margin and item["shift"] == 0.) for row in scenarios]
    ax.plot(sizes, probability, marker=marker, color=color, linewidth=2,
            label=f"Certify a difference below {int(margin * 100)} point{'s' if margin > .01 else ''}")
ax.plot(sizes, [row["directional"]["0.02"] for row in scenarios], marker="o",
        linestyle="--", color="#374c78", linewidth=2, label="Detect a 2-point increase")
ax.set_xscale("log")
ax.set_xticks(sizes, [f"{n:,}" for n in sizes])
ax.xaxis.set_minor_formatter(ticker.NullFormatter())
ax.set_ylim(-.035, 1.05)
ax.set_xlabel("Independent matched mock pairs")
ax.set_ylabel("Chance of passing the test")
ax.yaxis.set_major_formatter(ticker.PercentFormatter(1.))
ax.grid(axis="y", linestyle=":", alpha=.44)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(length=0)
ax.set_title("Detecting a difference requires fewer DESI mock pairs", loc="left", weight="bold", fontsize=15, pad=13)
ax.legend(loc="upper left", frameon=False, fontsize=9.5)
fig.savefig(root / "paired-decision-precision.png", dpi=180)
