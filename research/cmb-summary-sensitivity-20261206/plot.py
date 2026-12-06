"""Figure for the historical and alternate Planck/ACT summary fits."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

data = json.loads(Path("result.json").read_text())
cases = data["cases"]
style = dict(color="#182b41", fontsize=10)
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.titleweight": "bold"})
fig, ax = plt.subplots(figsize=(10.1, 6.1))
fig.patch.set_facecolor("#f8fafc")
ax.set_facecolor("#f8fafc")
index = np.arange(len(cases))
for j, (title, color, marker, rho, bias) in enumerate([
    ("Independent errors, no added offset", "#315c8c", "o", 0, 0),
    ("Correlation 0.50, no added offset", "#317f77", "s", 2, 0),
    ("Correlation 0.50 + up to 0.05° shared offset", "#a35432", "D", 2, 2),
]):
    values = [case["points"][rho]["bias"][bias]["worst_positive_null_margin"] for case in cases]
    ax.plot(values, index + .2*(j-1), marker=marker, color=color, linestyle="none", ms=7, label=title)
ax.set_yticks(index, [c["label"] for c in cases], **style)
ax.invert_yaxis()
ax.axvline(3, color="#7e8999", linestyle="--", linewidth=1.2)
ax.set_xlim(1.6, 4.5)
ax.set_xlabel("Conservative positive Gaussian null margin   σ", **style)
ax.tick_params(axis="both", length=0, colors="#31465c")
ax.spines[["top", "right", "left"]].set_visible(False)
ax.spines["bottom"].set_color("#cad3dd")
ax.grid(axis="x", alpha=.15)
ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(-.38, -.16), fontsize=9)
fig.text(.075,.93,"What moves the Planck–ACT rotation estimate?", fontsize=18, weight="bold", color="#142840")
fig.text(.075,.87,"Each row substitutes one published Planck fit. ACT stays fixed.", **style)
fig.subplots_adjust(left=.36, right=.96, top=.80, bottom=.23)
fig.savefig("cmb-summary-sensitivity.png", dpi=170, facecolor=fig.get_facecolor())
