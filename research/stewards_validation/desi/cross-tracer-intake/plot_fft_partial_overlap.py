"""Plot random-overlap reconstruction errors before and after noise correction."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
cases = json.loads((HERE / "fft-partial-overlap-results.json").read_text())["cases"]
figure, (noise, error) = plt.subplots(1, 2, figsize=(11, 4.2), layout="constrained")
figure.suptitle("Partial random overlap changes the DESI cross-spectrum noise",
                x=0.025, ha="left", fontsize=16, fontweight="bold", color="#172941")
colors = ("#9f5036", "#007d78")
names = ("Partial overlap", "Disjoint catalogs")
case_values = (cases["partial"], cases["disjoint"])
bars = noise.barh(names, [c["parent_shot_noise_gap"] for c in case_values], color=colors, height=0.48)
noise.bar_label(bars, labels=[f'{case_values[0]["parent_shot_noise_gap"]:,.1f}', "0"], padding=5)
noise.set(title="Noise omitted from the recombined monopole", xlabel="Raw shot-noise numerator",
          xlim=(0, 4900))
noise.invert_yaxis()

x = np.arange(2)
floor = 1e-13
for offset, key, title, color in (
    (-0.16, "omitted_cross_noise_error_relative_to_parent", "Without shared-random term", colors[0]),
    (0.16, "corrected_closure_relative_to_parent", "With shared-random term", colors[1]),
):
    error.bar(x + offset, [c[key][0] - floor for c in case_values], width=0.28, label=title, color=color,
              bottom=floor)
error.set(title="Closure against the direct parent FFT", yscale="log", ylim=(floor, 0.2),
          ylabel="Maximum error / parent peak", xticks=x, xticklabels=names)
error.legend(frameon=False, loc="upper right", fontsize=9)
for axes in (noise, error):
    axes.spines[["top", "right"]].set_visible(False)
figure.savefig(HERE / "fft-partial-overlap.png", dpi=160, facecolor="white",
               metadata={"Software": "Matplotlib"})
