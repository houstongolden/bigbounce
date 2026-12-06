"""Plot released random weight by the region of its named data donor."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(document, output):
    labels = ["North low", "North high", "South low", "South high"]
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 5.3), layout="constrained")
    fig.suptitle("DESI mock 1 randoms draw redshifts across analysis regions",
                 fontsize=15, weight="bold")
    fig.supxlabel("Named data donor region   ·   FFA random index 0   ·   0.8 < z < 1.1",
                  fontsize=10)
    for ax, (tracer, regions) in zip(axes, document["tracers"].items()):
        weights = 100 * np.vstack(
            [regions[cap]["donor_fkp_weight_fractions"] for cap in ("NGC", "SGC")]
        )
        matrix = ax.imshow(weights, cmap="Blues", vmin=0, vmax=50, aspect="equal")
        ax.set_title(tracer, loc="left", fontsize=13, weight="bold")
        ax.set_xticks(range(4), labels, rotation=24, ha="right")
        ax.set_yticks(range(4), labels)
        ax.tick_params(axis="both", length=0, pad=6)
        for spine in ax.spines.values():
            spine.set_visible(False)
        for (i, j), value in np.ndenumerate(weights):
            ax.text(j, i, f"{value:.1f}", ha="center", va="center",
                    color="white" if value >= 32 else "#112a47", fontsize=11,
                    weight="bold" if i == j else "normal")
    axes[0].set_ylabel("Receiving random region")
    fig.colorbar(matrix, ax=axes, shrink=0.69, label="Share of receiving FKP weight (%)")
    fig.savefig(output, dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lineage", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    plot(json.loads(args.lineage.read_text()), args.output)
