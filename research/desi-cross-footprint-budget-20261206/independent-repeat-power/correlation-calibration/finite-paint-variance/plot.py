"""Render the finite-paint planning results from the replay JSON."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
data = json.loads((root / "result.json").read_text())
plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})
fig, (left, right) = plt.subplots(1, 2, figsize=(11.5, 4.7), layout="constrained")
fig.suptitle("DESI paint-bank pilot · Shell 9", fontsize=19, fontweight="bold")

for cap, color, marker, line in zip(data["caps"], ("#146d79", "#9b4832"), ("o", "s"), ("-", "--"), strict=True):
    left.plot([row["banks"] for row in cap["batches"]],
              [100 * (row["exact_over_delta"] - 1) for row in cap["batches"]],
              color=color, marker=marker, linestyle=line, markerfacecolor="none",
              label=cap["cap"].title())
left.axvline(10, color="#b9b9b9", linewidth=1, linestyle=":")
left.annotate("≈22% at 10 banks", xy=(10, 22), xytext=(14, 37),
              arrowprops={"arrowstyle": "-", "color": "#555555"}, fontsize=11)
left.set(title="Finite-batch variance penalty", xlabel="Banks per cap per batch",
         ylabel="Exact variance above delta estimate (%)")
left.legend(frameon=False)

styles = (("One batch", "#146d79", "o"), ("Two batches", "#9b4832", "s"))
for batches, (label, color, marker) in enumerate(styles, 1):
    rows = [row for row in data["fixed_320_bank_designs"] if row["independent_batches"] == batches]
    right.plot([row["mocks"] for row in rows],
               [100 * row["modeled_power_tau_point_15"] for row in rows],
               color=color, marker=marker, label=label)
right.axhline(80, color="#555555", linestyle="--", linewidth=1)
right.text(15.8, 82, "Target", color="#555555", ha="right", fontsize=10)
right.set(title="Power at τ = 0.15 · 320 banks", xlabel="Mock realizations",
          ylabel="Modeled power (%)", xticks=[4, 5, 8, 10, 16], ylim=(0, 92))
right.legend(frameon=False, loc="center right")
fig.supxlabel("Gaussian planning model with fixed EZmock 1 correlations and known homogeneous noise", fontsize=10)
fig.savefig(root / "finite-paint-variance.png", dpi=180)
