import json
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
results = json.loads((ROOT / "result.json").read_text())
cells = [cell for cell in results["gaussian_cells"] if cell["tau"] == .15]
teal, blue, slate, dark = "#047d75", "#32649a", "#596c7b", "#16344a"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": dark,
                     "axes.labelcolor": dark, "axes.titlecolor": dark,
                     "xtick.color": slate, "ytick.color": slate})
fig, axes = plt.subplots(1, 2, figsize=(10.8, 5.0), sharey=True)
fig.subplots_adjust(left=.105, right=.97, top=.70, bottom=.25, wspace=.19)
fig.text(.105, .925, "Allowing unequal paint noise comes with a power cost", fontsize=17, weight="bold")
fig.text(.105, .86, "Simulated DESI contrasts · Between-mock log SD 0.15 · 12,000 trials per point",
         fontsize=9.5, color=slate)
for axis, method, heading in zip(axes, ("profile", "kendall"),
                                ("Profiled sign concordance", "Kendall rank test"), strict=True):
    for banks, color in ((10, slate), (40, blue), (80, teal)):
        group = [cell for cell in cells if cell["banks_per_cap_per_batch"] == banks]
        axis.plot([cell["mocks"] for cell in group],
                  [100 * cell[method]["rate"] for cell in group],
                  marker="o", color=color, linewidth=1.8, markersize=4,
                  label=f"{banks} banks per cap per batch")
    axis.axhline(80, color=slate, linestyle="--", alpha=.65, linewidth=1)
    axis.set(xlabel="Mocks", title=heading, ylim=(-2, 103), xticks=[8, 16, 32, 64])
    axis.spines[["top", "right"]].set_visible(False)
    axis.spines[["left", "bottom"]].set_color("#adbeca")
    axis.grid(axis="y", alpha=.20)
    axis.set_axisbelow(True)
axes[0].set_ylabel("Simulated rejection (%)")
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, ncol=3, loc="lower center", bbox_to_anchor=(.54, .02), frameon=False, fontsize=8)
fig.savefig(ROOT / "profiled-concordance.png", dpi=180, facecolor="white", metadata={"Software": "Matplotlib"})
