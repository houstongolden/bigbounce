"""Render marginal synthetic coverage with conditional Wilson intervals."""
import json
from pathlib import Path

import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
cases = json.loads((here / "results.json").read_text())["cases"]
fig, ax = plt.subplots(figsize=(8.8, 4.8), layout="constrained")
for offset, (rule, label, color, marker) in enumerate([
    ("fitted", "Biases fitted from each data set", "#17625c", "o"),
    ("oracle", "True simulation biases supplied", "#93481c", "s"),
    ("common", "Common conservative cutoff", "#55516e", "^"),
]):
    for i, case in enumerate(cases):
        p = case["counts"][rule] / case["n"]
        lo, hi = case["marginal_wilson95"][rule]
        ax.errorbar(100*p, i + 0.18*(offset-1), xerr=[[100*(p-lo)], [100*(hi-p)]],
                    color=color, marker=marker, capsize=2.2, markersize=5,
                    label=label if i == 0 else None)
ax.axvline(68.27, color="#555", lw=1, linestyle="--", label="Nominal 68.27%")
ax.set(yticks=range(len(cases)), yticklabels=[
    f"{case['point'][0]:g}     ({case['point'][1]:.2f}, {case['point'][2]:.2f})"
    for case in cases], xlabel="Coverage on 384 fresh realizations per setting (%)",
    ylabel="Contrast     (low bias, high bias)", xlim=(52,100))
ax.invert_yaxis()
ax.set_title("Selecting calibration from fitted biases changes coverage", loc="left")
ax.legend(loc="upper center", bbox_to_anchor=(.5,-.15), ncol=2, frameon=False)
ax.spines[["top","right"]].set_visible(False)
fig.savefig(here / "coverage.png", dpi=160)
