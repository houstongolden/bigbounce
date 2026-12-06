"""Render the measured shell RMS for each released-catalogue region."""
import json
from pathlib import Path
import sys
import matplotlib.pyplot as plt

data = json.loads(Path(sys.argv[1]).read_text())
fig, panels = plt.subplots(2, 2, figsize=(9, 6), sharex=True, sharey=True, layout="constrained")
fig.suptitle("Keeping redshift moves local changes the cross-power response", fontsize=15)
colors = {"broad": "#3b385d", "0.05": "#117d8a", "0.0125": "#c16628"}
labels = {"broad": "Full overlap", "0.05": r"$\Delta z=0.05$", "0.0125": r"$\Delta z=0.0125$"}
for ax, (region, result) in zip(panels.flat, data.items(), strict=True):
    cap, latitude = region.split("_")
    ax.set_title(f"{'North' if cap == 'NGC' else 'South'} · {latitude} Galactic latitude", loc="left")
    for name, color in colors.items():
        ax.plot(result["k_hmpc"], result["arms"][name]["rms_pct"], color=color,
                label=labels[name], marker="o", markersize=3, linewidth=1.6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(bottom=0)
panels[0, 0].legend(frameon=False, loc="upper left", fontsize=8)
fig.supxlabel(r"Wavenumber $k$ ($h\,\mathrm{Mpc}^{-1}$)")
fig.supylabel("Shift RMS (% of regional baseline peak)")
fig.savefig(sys.argv[2], dpi=210)
