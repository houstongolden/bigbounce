"""Show the sources of the outgoing third harmonic and window sensitivity."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

records = json.loads(Path("tensor-retarded-budget.json").read_text())["cases"][-2:]
fig, (budget, timing) = plt.subplots(1, 2, figsize=(10.4, 4.4), layout="constrained")
colors = ("#243854", "#ad6542")
names = ("Zero cubic momentum", "Zero cubic velocity")
positions = np.arange(5)
for index, (record, color, name) in enumerate(zip(records, colors, names, strict=True)):
    contributions = [item["weighted_source"] for item in record["windows"][1]["intervals"]]
    values = [record["incoming_propagated"], *contributions, record["direct_curvature"]]
    budget.bar(positions + (index - .5) * .36, np.array(values) / 1e-6, .36, color=color, label=name)
budget.set_xticks(positions, ("Incoming", "Before", "Near", "After", "Outgoing"))
budget.set_title("Incoming and sourced contributions", loc="left", fontweight="bold")
budget.set_ylabel("Normalized curvature coefficient (millionths)")
budget.axhline(0, color="#aeb6c1", linewidth=.8)
budget.legend(loc="upper left", frameon=False, fontsize=9)

windows = records[0]["windows"]
widths = [100 * window["fraction_of_each_clock_leg"] for window in windows]
for idx, (title, color) in enumerate(zip(("Before", "Near", "After"), ("#79899e", "#ad6542", "#243854"), strict=True)):
    shares = []
    for window in windows:
        values = [item["weighted_source"] for item in window["intervals"]]
        shares.append(100 * values[idx] / sum(values))
    timing.plot(widths, shares, "o-", color=color, linewidth=2, label=title)
timing.set_title("How the time split depends on window width", loc="left", fontweight="bold")
timing.set(xlabel="Near-window fraction of each clock leg (%)", ylabel="Share of the sourced contribution (%)")
timing.set_xticks(widths)
timing.set_ylim(0, 80)
timing.legend(loc="center right", frameon=False, fontsize=9)
for axis in (budget, timing):
    axis.spines[["top", "right"]].set_visible(False)
fig.savefig("tensor-retarded-budget.png", dpi=180)
