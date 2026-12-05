"""Show where the frozen sign score breaks under nuisance shifts."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
doc = json.loads((HERE / "gaussian-sign-stress-results.json").read_text())
fig, axes = plt.subplots(2, 3, figsize=(11, 6.7), sharex=True, sharey=True)
fig.subplots_adjust(left=.14, right=.87, top=.79, bottom=.13, wspace=.22, hspace=.32)
fig.text(.105, .94, "A fixed DESI sign score under tracer-bias shifts", fontsize=20,
         color="#182c40", weight="bold")
fig.text(.105, .881, "Released mock-1 windows · Exact probabilities under a fixed synthetic Gaussian covariance",
         fontsize=10.5, color="#47576b")
for col, common in enumerate((-40, 0, 40)):
    cells = [cell for cell in doc["cells"] if cell["common_fnl"] == common]
    weakest = np.array([min(cell["endpoints"][str(f)]["correct_probability"] for f in (-40, 40))
                        for cell in cells]).reshape(3, 3)
    null = np.array([cell["endpoints"]["0"]["positive_probability"]
                     for cell in cells]).reshape(3, 3)
    axes[0, col].set_title(f"Common fₙₗ = {common:+d}" if common else "Common fₙₗ = 0", pad=10)
    for row, matrix, cmap, bounds in ((0, weakest, "viridis", (0, 1)), (1, null, "RdBu_r", (0, 1))):
        ax = axes[row, col]
        image = ax.imshow(matrix, origin="lower", cmap=cmap, vmin=bounds[0], vmax=bounds[1])
        ax.set_xticks([0, 1, 2], ["−0.4", "0", "+0.4"])
        ax.set_yticks([0, 1, 2], ["−0.4", "0", "+0.4"])
        ax.tick_params(length=0)
        for i, j in np.ndindex(matrix.shape):
            value = matrix[i, j]
            rgba = image.cmap(image.norm(value))
            luminance = np.dot(rgba[:3], [.2126, .7152, .0722])
            label = "<1%" if value < .01 else ">99%" if value > .99 else f"{value:.0%}"
            ax.text(j, i, label, ha="center", va="center",
                    color="white" if luminance < .49 else "#102231", fontsize=11, weight="bold")
        if col == 2:
            fig.colorbar(image, ax=axes[row], fraction=.03, pad=.035, format=lambda value, _: f"{value:.0%}")
axes[0, 0].set_ylabel("Low-latitude bias shift")
axes[1, 0].set_ylabel("Low-latitude bias shift")
axes[1, 1].set_xlabel("High-latitude bias shift", labelpad=10)
fig.text(.902, .672, "Minimum sign\naccuracy", fontsize=9, color="#47576b")
fig.text(.902, .282, "Positive at\nzero contrast", fontsize=9, color="#47576b")
fig.text(.105, .041, "Each cell takes the same score and threshold. First row uses injected differences of −40 and +40.",
         fontsize=9, color="#47576b")
fig.savefig(HERE / "gaussian-sign-stress.png", dpi=180, facecolor="white")
