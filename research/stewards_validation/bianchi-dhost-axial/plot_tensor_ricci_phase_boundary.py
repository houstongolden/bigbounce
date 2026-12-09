"""Plot the curvature harmonic for two cubic boundary preparations."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

cases = json.loads(Path("tensor-ricci-phase-boundary.json").read_text())["cases"]
by_boundary = {name: [row for row in cases if row["incoming_cubic_boundary"] == name]
               for name in ("zero_canonical_momentum", "zero_coordinate_velocity")}
styles = (
    ("zero_canonical_momentum", "Zero cubic canonical momentum", "#192b48", "-"),
    ("zero_coordinate_velocity", "Zero cubic coordinate velocity", "#a95a37", "--"),
)
phases = np.linspace(-.5, .5, 601)
x, y = np.cos(np.pi * phases), np.sin(np.pi * phases)
basis = np.array([x**3, x*x*y, x*y*y, y**3]).T
fig, (shape, envelope) = plt.subplots(1, 2, figsize=(10.8, 4.1), layout="constrained")
for key, label, color, style in styles:
    rows = by_boundary[key]
    row = rows[-1]
    cubic = np.asarray(row["coefficients"])[:, 1]
    shape.plot(phases, (basis @ cubic) / 1e-6, style, color=color, lw=2, label=label)
    nodes = row["third_harmonic_zero_phases_over_pi"]
    shape.scatter(nodes, np.zeros(len(nodes)), color=color, s=23, zorder=3)
    envelope.loglog(
        [item["entry_ratio"] for item in rows],
        [abs(item["third_harmonic_maximum"]["coefficient"]) for item in rows],
        style, marker="o", color=color, lw=2, label=label,
    )
shape.set_title("Third harmonic across incoming phase", loc="left", fontweight="bold")
shape.axhline(0, color="#b9c1cc", linewidth=.8)
shape.set(xlabel=r"Incoming phase $\theta/\pi$", ylabel=r"Curvature coefficient ($10^{-6}$)")
envelope.set_title("Peak magnitude across phases", loc="left", fontweight="bold")
envelope.set(xlabel=r"Incoming $K/|H|$", ylabel="Normalized third-harmonic coefficient")
ranges = [row["entry_ratio"] for row in next(iter(by_boundary.values()))]
envelope.set_xticks(ranges, [f"{r:.2f}" for r in ranges])
envelope.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
envelope.grid(axis="y", alpha=.23)
for ax in (shape, envelope):
    ax.spines[["top", "right"]].set_visible(False)
fig.legend(*shape.get_legend_handles_labels(), loc="outside lower center", ncols=2, frameon=False)
fig.savefig("tensor-ricci-phase-boundary.png", dpi=180)
