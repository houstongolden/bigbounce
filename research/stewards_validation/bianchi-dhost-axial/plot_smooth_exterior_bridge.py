"""Plot the tested principal speeds and axial transfer sensitivity."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
rows = json.loads((root / "smooth-exterior-bridge.json").read_text())["results"]["DOP853"]
fig, (principal, sensitivity) = plt.subplots(1, 2, figsize=(10.5, 3.6), layout="constrained")
colors = ("#234f73", "#268680", "#826c38", "#a84332")
for row, color in zip(rows, colors, strict=True):
    principal.plot(row["phi"], row["min_speed_squared_by_phi"], "o-", color=color,
                   markersize=2.5, label=f'{row["half_width"]:.3f}')
principal.set(xlabel="Scalar clock φ", ylabel="Minimum squared characteristic speed", ylim=(.78, 1.03))
principal.legend(title="Half-width", loc="lower left", frameon=False, fontsize=8)

widths = [row["half_width"] for row in rows]
gains = [row["tensor"]["instantaneous_input_amplitude_ratio"] for row in rows]
sensitivity.plot(widths, [1e6*(gain/gains[0]-1) for gain in gains], "o-", color="#234f73")
sensitivity.set(xlabel="Transition half-width in φ", ylabel="Axial amplitude change (ppm)")
sensitivity.set_xticks(widths)
for axes in (principal, sensitivity):
    axes.spines[["top", "right"]].set_visible(False)
    axes.tick_params(labelsize=9)
fig.savefig(root / "smooth-exterior-bridge.png", dpi=180)
