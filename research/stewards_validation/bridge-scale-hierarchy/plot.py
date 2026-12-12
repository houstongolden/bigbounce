"""Render the bridge hierarchy figure from the measured replay receipt."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
receipt, = [entry for entry in json.loads((HERE / "receipt.json").read_text())
            if entry["figure_data"] is not None]
data = receipt["figure_data"]
background, ink, neutral = "#f7f8fb", "#18243b", "#586579"
blue, plum = "#2157a0", "#933965"
plt.rcParams.update({
    "figure.facecolor": background, "axes.facecolor": background,
    "text.color": ink, "axes.labelcolor": ink, "axes.titlecolor": ink,
    "xtick.color": ink, "ytick.color": ink, "font.size": 12,
    "axes.spines.top": False, "axes.spines.right": False,
})
fig, (tensor, scalar) = plt.subplots(2, 1, figsize=(8.8, 8.15), layout="constrained")
fig.suptitle("Scales across the axial bounce", fontweight="bold", fontsize=21)
fig.get_layout_engine().set(h_pad=.15, w_pad=.16)

phase, fundamental, harmonic = zip(*data["tensor"])
tensor.semilogy(phase, fundamental, color=blue, linewidth=2.4, label="Fundamental")
tensor.semilogy(phase, harmonic, color=plum, linewidth=2.4, linestyle="--", label="Third harmonic")
tensor.axvline(0, color=neutral, linewidth=1, linestyle=":")
tensor.annotate("Bounce", xy=(0, .76), xycoords=("data", "axes fraction"),
                xytext=(-7, 0), textcoords="offset points", color=neutral, ha="right")
tensor.set(xlabel=r"Field clock $\phi$", ylabel=r"Tensor frequency / curvature scale")
tensor.set_title("Tensor frequency through the bridge and bounce", loc="left", fontsize=14, fontweight="bold")
tensor.legend(loc="lower left", frameon=False, ncol=2)

crossings = receipt["fixed_metric_scalar_boundaries"]
for branch, crossing, color, linestyle, label in zip(
    data["scalar"], crossings, (blue, plum), ("-", "--"),
    ("Before oscillations cease", "After oscillations resume"), strict=True,
):
    distance, ratio = zip(*branch)
    scalar.loglog(distance, ratio, color=color, linewidth=2.4, linestyle=linestyle, label=label)
    position = abs(crossing["curvature_scale_crossing"]["phi"] - crossing["phi_px_zero"])
    scalar.scatter(position, 1, facecolor=background, edgecolor=color, s=60, linewidth=2, zorder=4)
scalar.set(xlabel=r"Distance from scalar boundary, $|\phi-\phi_*|$",
           ylabel="Tree energy / curvature scale")
scalar.set_title("Scalar scattering estimate on the fixed metric", loc="left", fontsize=14, fontweight="bold")
scalar.legend(loc="upper left", frameon=False)

for axes in (tensor, scalar):
    axes.axhline(1, color=neutral, linewidth=1.1, linestyle=":", zorder=0)
    axes.grid(axis="y", which="major", color="#dbe1eb", linewidth=.65)
    axes.set_axisbelow(True)
    for side in ("bottom", "left"):
        axes.spines[side].set_color("#9ba8bc")

fig.savefig(HERE / "bridge-scales.png", dpi=160)
