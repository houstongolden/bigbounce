"""Plot the fixed-physical-wavenumber response from response.py's results.json."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parent
data = json.loads((root / "results.json").read_text())
strain = 0.001
axial_slope = data["deep_exit_axial_prediction"]

def prediction(mu):
    return 100 * strain * axial_slope * (3 * mu**2 - 1) / 2

points = sorted((float(mu), 100 * (ratio - 1))
                for mu, ratio in data["power_ratios"].items())
with (root / "directional-power.csv").open("w", newline="") as out:
    writer = csv.writer(out)
    writer.writerow(["abs_axial_direction_cosine", "integrated_power_change_percent",
                     "linear_prediction_percent"])
    for mu, change in points:
        writer.writerow([mu, change, prediction(mu)])

fig, ax = plt.subplots(figsize=(5.4, 3.8), layout="constrained")
mu = np.linspace(0, 1, 200)
ax.axhline(0, color="#898b90", lw=0.8)
ax.plot(mu, prediction(mu), lw=2, color="#2b6174", label="Linear prediction")
ax.scatter(*zip(*points), marker="o", s=57, facecolors="white", edgecolors="#973810",
           linewidths=2, label="Integrated modes", zorder=3)
ax.set(xlim=(-.045,1.045), ylim=(-.34,.21),
       xlabel="Alignment with the shear axis  |cos θ|",
       ylabel="Power change from isotropic case (%)")
ax.set_xticks([0,.25,.5,.75,1], ["0\ntransverse","0.25","0.5","0.75","1\naxial"])
ax.spines[["top","right"]].set_visible(False)
ax.legend(frameon=False, loc="lower left")
fig.savefig(root / "directional-power.png", dpi=190)
