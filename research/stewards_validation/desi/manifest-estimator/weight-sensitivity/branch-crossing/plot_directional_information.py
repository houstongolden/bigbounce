"""Plot representative bounds on detection power for either sign."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "directional-information-results.json").read_text())
markers = [
    ("finite_pair", "Finite-grid null · any test", "#486990", "o"),
    ("continuous_pair", "Closer feasible null · any test", "#207c71", "D"),
    ("finite_affine", "Finite-grid null · affine only", "#b55d39", "s"),
]
fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharex=True, sharey=True)
fig.subplots_adjust(left=.18, right=.96, top=.70, bottom=.26, wspace=.32)
fig.text(.09, .93, "How much directional power can a DESI sign test have?",
         fontsize=19, color="#182d42", weight="bold")
fig.text(.09, .85, "Released mock-1 windows · Synthetic Gaussian covariance · At most 5% size per direction",
         fontsize=10.5, color="#496077")
for ax, sign in zip(axes, (-40, 40)):
    rows = [r for r in data["endpoints"] if r["injection"]["contrast"] == sign]
    nominal = next(r for r in rows if not any(r["injection"][k]
                   for k in ("low_bias_shift", "high_bias_shift", "common_fnl")))
    weak = min(rows, key=lambda r: r["continuous_pair"]["power_upper"])
    ax.set_title(f"True contrast {sign:+d}", loc="left", pad=11, weight="bold")
    ax.axvline(data["alpha_per_direction"], color="#72869a", linestyle="--", linewidth=1)
    for index, (key, label, color, marker) in enumerate(markers):
        for row_index, row in enumerate((nominal, weak)):
            estimate = row[key]["power_upper"]
            ordinate = row_index + (index - 1) * .17
            ax.scatter(estimate, ordinate, color=color, marker=marker, s=45,
                       label=label if row_index == 0 else None)
            ax.text(estimate + .011, ordinate, f"{estimate:.1%}", va="center", fontsize=9, color=color)
    ax.set_xlim(.02, .31)
    ax.set_ylim(1.5, -.5)
    ax.set_yticks([0, 1], ["Nominal\nnuisance values", "Weakest\ncontinuous pair"])
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.tick_params(axis="both", length=0, pad=8, labelcolor="#496077")
    ax.spines[:].set_visible(False)
    ax.set_xlabel("Upper bound on correct directional calls", labelpad=8)
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower left", bbox_to_anchor=(.085, .024), frameon=False, ncol=3, fontsize=9.5)
fig.savefig(HERE / "directional-information.png", dpi=180, facecolor="white")
