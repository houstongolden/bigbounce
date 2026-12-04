"""Regenerate CSV and PNG from the tighter integration."""
import csv
import json
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

root = Path(__file__).resolve().parent
data = json.loads((root / "result.json").read_text())[-1]
rows = [
    ("First field alone", data["phi"]),
    ("Second field alone", data["psi"]),
    ("Independent seeds", data["independent"]),
    ("Coherent interference", 2 * data["cross_re"]),
    ("Coherent seeds", data["coherent"]),
]
with (root / "powers.csv").open("w", newline="") as out:
    writer = csv.writer(out)
    writer.writerow(["quantity", "dimensionless_power"])
    writer.writerows(rows)
fig, ax = plt.subplots(figsize=(6, 3.8), layout="constrained")
for index, ((label, power), color) in enumerate(zip(rows, ["#80929e", "#80929e", "#006e75", "#ba6721", "#274b71"])):
    value = power * 1e9
    ax.barh(index, value, color=color, height=.62)
    ax.text(value+.045, index, f"{value:.3f}", va="center", fontsize=11)
ax.set_yticks(range(len(rows)), [row[0] for row in rows], fontsize=11)
ax.invert_yaxis()
ax.set_xlim(0, 2.55)
ax.xaxis.set_major_locator(MultipleLocator(.5))
ax.set_xlabel(r"Dimensionless curvature power  ($10^{-9}$)")
ax.set_title("How seed covariance changes the pivot power", loc="left", fontsize=14, pad=14)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(axis="y", length=0)
fig.savefig(root / "powers.png", dpi=180)
