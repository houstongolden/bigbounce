"""Plot the effect of moving the higher-order reset on matched linear waves."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rows = json.loads(Path("tensor-entry-slice-scan.json").read_text())["cases"]
labels = ("Zero linear velocity at reference", "Phase of reference curvature peak")
styles = (("#475e79", "o", "--"), ("#a85e39", "s", "-"))
fig, ax = plt.subplots(figsize=(7.8, 4.5), layout="constrained")
for label, style, anchor in zip(labels, styles, rows[:2], strict=True):
    group = [row for row in rows if row["reference_phase_over_pi"] == anchor["reference_phase_over_pi"]]
    ax.loglog(
        [row["contraction_efolds_until_bounce"] for row in group],
        [abs(row["outgoing_ricci_cubic_coefficients"][1]) for row in group],
        marker=style[1], color=style[0], linestyle=style[2], lw=2, label=label,
    )
ax.set_title("Earlier resets amplify the outgoing curvature harmonic", loc="left", fontweight="bold")
ax.set(xlabel="Contraction after setting the higher-order data (e-folds)",
       ylabel="Magnitude of normalized outgoing third harmonic")
ax.legend(frameon=False, loc="lower right")
ax.grid(axis="y", which="major", alpha=.24)
ax.spines[["top", "right"]].set_visible(False)
fig.savefig("tensor-entry-slice-scan.png", dpi=180)
