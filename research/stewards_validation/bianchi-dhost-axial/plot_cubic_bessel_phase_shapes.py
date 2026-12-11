"""Show how the fitted phase curves change before and after alignment."""

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def evaluate(harmonics, theta):
    a, b, c, d = harmonics
    return a*np.cos(theta) + b*np.sin(theta) + c*np.cos(3*theta) + d*np.sin(3*theta)


def draw(report, output):
    samples = [row for row in report["samples"] if row["clock"] == report["reference"]["clock"]]
    figure, (matched, aligned) = plt.subplots(1, 2, figsize=(9.3, 4), constrained_layout=True)
    figure.suptitle("Wavenumber shifts the zero while the phase shape stays close",
                    x=.02, ha="left", fontsize=14, weight="bold")
    degrees = np.linspace(0, 180, 1001)
    theta = np.radians(degrees)
    for row, color in zip(samples, plt.get_cmap("viridis")(np.linspace(.12, .82, len(samples))), strict=True):
        coefficients = row["normalized_aligned_harmonics"]
        matched.plot(degrees, evaluate(coefficients, theta-row["first_harmonic_phase_radians"]),
                     color=color, label=f'{row["factor"]:.2f}')
        aligned.plot(degrees, evaluate(coefficients, theta), color=color)
    matched.set_title("Phase at the match")
    aligned.set_title("Aligned first harmonic")
    matched.set_ylabel("Normalized exit coefficient")
    for axis in (matched, aligned):
        axis.axhline(0, color="#9aa5b3", linewidth=.8)
        axis.set_xlim(0, 180)
        axis.set_xlabel("Phase (degrees)")
        axis.spines[["top", "right"]].set_visible(False)
    handles, labels = matched.get_legend_handles_labels()
    figure.legend(handles, labels, title="Wavenumber ratio", frameon=False,
                  loc="outside lower center", ncols=len(samples), fontsize=8, title_fontsize=8)
    figure.savefig(output, dpi=180, facecolor="white")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    draw(json.loads(args.report.read_text()), args.output)
