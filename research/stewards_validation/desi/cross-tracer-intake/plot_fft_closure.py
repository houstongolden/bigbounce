"""Visualize the two cross-estimator effects from the native mock-1 receipt."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
receipt = json.loads((HERE / "fft-closure-results.json").read_text())
regions = receipt["regions"]
labels = ["NGC low", "NGC high", "SGC low", "SGC high"]
native = [r for name, r in regions.items() if name.endswith("_96")]
fig, (shot, order) = plt.subplots(1, 2, figsize=(11, 4.2), layout="constrained")
fig.suptitle("Two cross-spectrum effects in released QSO mock 1",
             x=0.03, ha="left", fontsize=16, fontweight="bold", color="#15243c")

percent = [row["predicted_shared_random_noise"] / row["shot_noise_numerators"]["full"] * 100
           for row in native]
bars = shot.bar(labels, percent, color="#3152a1")
shot.bar_label(bars, labels=[f"{value:.2f}%" for value in percent], fontsize=10, padding=4)
shot.set(title="Reusing random points adds shot noise", ylabel="Share of parent noise numerator (%)",
         ylim=(0, max(percent) * 1.22))
for name, color in zip(("NGC_low_96", "NGC_low_128"), ("#3152a1", "#b54e39")):
    row = regions[name]
    first = np.asarray(row["ordered_cross_raw"]["ab"][1])
    second = np.asarray(row["ordered_cross_raw"]["ba"][1])
    scale = np.max(np.abs(row["raw_parent"][1]))
    order.plot(row["k"], 100 * (first - second) / scale, marker="o", label=f"{row['mesh']}³ mesh", color=color)
order.axhline(0, color="#748198", linewidth=1)
order.set(title="Line-of-sight ordering changes P₂ in NGC low",
          xlabel="Wavenumber k (h/Mpc)", ylabel="AB − BA (% of peak parent |P₂|)")
order.legend(frameon=False)
for ax in (shot, order):
    ax.spines[["top", "right"]].set_visible(False)
fig.savefig(HERE / "fft-closure.png", dpi=160, facecolor="white", metadata={"Software": "Matplotlib"})
