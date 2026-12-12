"""Plot the sampled principal-frequency comparison near the two crossings."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

HERE = Path(__file__).resolve().parent
cases = json.loads((HERE / "local-scattering-window-receipt.json").read_text())
row, = [case for case in cases if case["method"] == "DOP853" and case["width"] == .01]
ink, ground, muted = "#19243a", "#f7f9fc", "#55647d"
plt.rcParams.update({
    "figure.facecolor": ground, "axes.facecolor": ground, "axes.labelcolor": ink,
    "text.color": ink, "xtick.color": ink, "ytick.color": ink,
    "axes.spines.top": False, "axes.spines.right": False, "font.size": 12,
})
fig, ax = plt.subplots(figsize=(8.8, 4.9), layout="constrained")
fig.get_layout_engine().set(h_pad=.14, w_pad=.17)
for crossing, name, color, linestyle in zip(
    row["crossings"], ("Incoming crossing", "Outgoing crossing"),
    ("#2157a0", "#933965"), ("-", "--"), strict=True,
):
    track = crossing["figure_track"]
    offsets = [entry["field_offset"] * 1000 for entry in track]
    ratios = [entry["fastest_principal_frequency_over_curvature_at_3k"] for entry in track]
    ax.semilogy(offsets, ratios, color=color, linestyle=linestyle, linewidth=2.4, label=name)
    ax.scatter(0, crossing["center"]["fastest_principal_frequency_over_curvature_at_3k"],
               facecolor=ground, edgecolor=color, linewidth=2, s=58, zorder=4)

ax.axhline(1, color=muted, linewidth=1, linestyle=":")
ax.axvline(0, color="#acb5c3", linewidth=1, linestyle=":")
ax.annotate("Frequency equals curvature scale", xy=(-.98, 1), xytext=(0, 8),
            textcoords="offset points", fontsize=10, color=muted)
ax.set(title="Principal frequencies near the isolated scalar crossings",
       xlabel="Field offset from each crossing (×10⁻³)",
       ylabel="Fastest frequency at 3k / curvature scale")
ax.title.set_fontweight("bold")
ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
ax.set(xlim=(-1.04, 1.04), ylim=(.008, 1.38))
ax.set_yticks((.01, .03, .1, .3, 1.))
ax.legend(frameon=False, loc="upper right", bbox_to_anchor=(1, .90))
for edge in ("bottom", "left"):
    ax.spines[edge].set_color("#9ba8bc")
fig.savefig(HERE / "local-scattering-window.png", dpi=160)
