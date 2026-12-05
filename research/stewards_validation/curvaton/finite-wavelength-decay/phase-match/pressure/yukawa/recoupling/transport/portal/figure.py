"""Plot the fitted portal/entropy histories against the ACT fluid limits."""

import json
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
cases = json.loads((HERE / "results.json").read_text())
fig, ax = plt.subplots(figsize=(7.1, 4.2), layout="constrained")
for turnover, color in [(8e8, "#a74068"), (3e8, "#23766f")]:
    subset = [case for case in cases if case["turnover_GeV"] == turnover]
    ax.plot(
        [case["extra_visible_bosonic_degrees"] for case in subset],
        [case["late"]["delta_N_eff"] for case in subset],
        marker="o", lw=2, color=color, label=f"Portal turnover at {turnover/1e8:.0f} × 10⁸ GeV",
    )
for limit, name, style in [
    (.134, "ACT + Planck + lensing + BAO", "--"),
    (.114, "ACT + Planck primary CMB", ":"),
]:
    ax.axhline(limit, ls=style, lw=1.5, color="#4d5c70", label=name)
ax.set(
    title="Dark radiation after portal turnover",
    xlabel="Additional visible bosonic degrees before entropy release",
    ylabel=r"Extra radiation $\Delta N_{\rm eff}$",
    xticks=[0, 16, 24, 32], ylim=(.093, .203),
)
ax.spines[["right", "top"]].set_visible(False)
ax.grid(axis="y", alpha=.16)
ax.legend(loc="upper right", fontsize=8, frameon=False)
fig.savefig(HERE / "portal-and-entropy.png", dpi=200, facecolor="white")
