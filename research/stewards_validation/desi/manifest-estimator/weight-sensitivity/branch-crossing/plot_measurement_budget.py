"""Plot how hypothetical independent readouts change the directional power bounds."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent
rows = json.loads((HERE / "measurement-budget-results.json").read_text())["endpoints"]
labels = [
    ("Current bandpowers", lambda r: r["current_power_upper"]),
    ("Tight nuisance measurements", lambda r: r["readouts"]["tight_nuisance"]["power_upper"]),
    ("Perfect nuisance knowledge", lambda r: r["perfect_nuisance"]["power_upper"]),
    ("Tight nuisance + contrast readout", lambda r: r["readouts"]["tight_nuisance_plus_contrast"]["power_upper"]),
]
fig, axes = plt.subplots(1, 2, figsize=(11.6, 5.2), sharex=True, sharey=True)
fig.subplots_adjust(left=.27, right=.97, top=.73, bottom=.22, wspace=.28)
fig.text(.07, .93, "Which measurements could improve the DESI sign test?",
         fontsize=19, weight="bold", color="#192f43")
fig.text(.07, .859, "Hypothetical independent readouts · Released mock-1 windows · 5% directional size",
         fontsize=10.5, color="#425975")
palette = ("#5b718e", "#307d75", "#24635f", "#a45a3a")
for ax, sign in zip(axes, (-40, 40)):
    same_sign = [r for r in rows if r["injection"]["contrast"] == sign]
    nominal = next(r for r in same_sign if not any(r["injection"][k]
                   for k in ("low_bias_shift", "high_bias_shift", "common_fnl")))
    weak = min(same_sign, key=lambda r: r["perfect_nuisance"]["power_upper"])
    ax.axvline(.8, color="#7e8da0", alpha=.8, linestyle="--", linewidth=1)
    for i, ((_, evaluate), color) in enumerate(zip(labels, palette)):
        a, b = evaluate(weak), evaluate(nominal)
        ax.plot([a, b], [i, i], color=color, alpha=.46, linewidth=2)
        ax.scatter(a, i, facecolor="white", edgecolor=color, s=37, zorder=3)
        ax.scatter(b, i, color=color, s=44, zorder=4)
        ax.text(b+.025, i, f"{b:.1%}", va="center", fontsize=10, color=color)
    ax.set_title(f"True contrast {sign:+d}", loc="left", weight="bold", pad=11)
    ax.set_yticks(range(len(labels)), [label for label, _ in labels])
    ax.set_ylim(3.55,-.55)
    ax.set_xlim(0, .98)
    ax.set_xticks([0,.2,.4,.6,.8])
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.set_xlabel("Upper bound on correct directional calls")
    ax.tick_params(axis="both", length=0, pad=8, labelcolor="#425975")
    ax.spines[:].set_visible(False)
fig.text(.07, .050, "Filled points show nominal settings. Open points show the weakest case with known nuisances.",
         fontsize=9.5, color="#425975")
fig.savefig(HERE / "measurement-budget.png", dpi=180, facecolor="white")
