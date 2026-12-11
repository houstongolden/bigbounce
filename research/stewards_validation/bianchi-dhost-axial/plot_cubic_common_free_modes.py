"""Show the zero-crossing transition for a mode perturbation shared across starts."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from cubic_incoming_cutoff import projective_roots
from summarize_cubic_exterior_boundary import values


def draw(analysis, baseline, output):
    reference = np.array(baseline["maps"][1]["basis"])
    estimate = analysis["root_change_estimates"][1]
    direction = np.array(estimate["mode_amplitudes"]) @ np.array(analysis["response_basis"])
    before, after = reference + .99*direction, reference + 1.01*direction
    near = np.degrees(estimate["phase"])
    fig, (left, right) = plt.subplots(1, 2, figsize=(9.1, 4), constrained_layout=True)
    ratio = analysis["factor"]
    fig.suptitle(f"Incoming-mode sensitivity at wavenumber ratio {ratio:.2f}",
                 x=.02, ha="left", fontsize=15, weight="bold")
    label = "Exit cubic coefficient"
    for ax, limits in ((left, (0., 180.)), (right, (near-4, near+4))):
        phase = np.linspace(*limits, 1501)
        for curve, color, name in ((before, "#526d91", "99% of critical amplitude"),
                                   (after, "#a34429", "101% of critical amplitude")):
            ax.plot(phase, values(curve, np.radians(phase)), color=color, label=name, linewidth=1.6)
            roots = [np.degrees(r) for r in projective_roots(curve) if limits[0] < np.degrees(r) < limits[1]]
            ax.scatter(roots, [0.]*len(roots), s=23, color=color, zorder=3)
        ax.axhline(0, color="#a9b1bc", linewidth=.7)
        ax.set(xlim=limits, xlabel="Phase (degrees)", ylabel=label)
        for edge in ("right", "top"):
            ax.spines[edge].set_visible(False)
        ax.grid(axis="y", alpha=.2)
        ax.set_axisbelow(True)
    handles, names = left.get_legend_handles_labels()
    fig.legend(handles, names, frameon=False, fontsize=8, loc="outside lower center", ncols=2)
    right.set_title("Near the new zero pair", fontsize=11)
    fig.savefig(output, dpi=170, facecolor="white")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("analysis", "baseline", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    draw(json.loads(args.analysis.read_text()), json.loads(args.baseline.read_text()), args.output)
