"""Generate publication figures from the replayed transport and verification receipts."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 10,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "axes.linewidth": 0.65,
    "pdf.fonttype": 42,
})

BLUE = "#22527c"
RUST = "#ab4b29"
GRAY = "#747b82"


def save(fig, name):
    fig.savefig(ROOT / "figures" / f"{name}.pdf")
    fig.savefig(ROOT / "figures" / f"{name}.png", dpi=300)
    plt.close(fig)


def axes(height):
    fig, ax = plt.subplots(figsize=(3.4, height), layout="constrained")
    ax.spines[["top", "right"]].set_visible(False)
    return fig, ax


def restarts(transport):
    fig, ax = axes(2.55)
    methods = transport["methods"]
    labels = ["Direct", r"Carry at $\phi=-0.08$", r"Carry at $g=1$", r"Reset at $g=1$"]
    for method, offset, marker, color in (
        ("DOP853", 0.075, "o", BLUE),
        ("Radau", -0.075, "s", RUST),
    ):
        row = methods[method]
        values = [row["curvature"], *(cut["curvature"] for cut in row["cuts"]), row["reset_curvature"]]
        ax.semilogx(values, np.arange(len(labels)) + offset, marker, color=color, label=method, ms=4)
    ax.set_yticks(range(len(labels)), labels)
    ax.invert_yaxis()
    ax.set_xlim(2e-6, 5e-3)
    ax.set_xlabel(r"Outgoing cubic Ricci coefficient $\mathcal{R}_3$")
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(0.02, 0.54))
    ax.grid(axis="x", which="major", color="#dddddd", linewidth=0.5)
    save(fig, "full-state-restarts")


def boundary(transport, verification):
    fig, ax = axes(2.7)
    row = transport["methods"]["DOP853"]
    baseline = row["curvature"]
    a_star = row["cancelling_initial_a3"]
    gain = verification["independent_free_mode"]["gain_by_cell_count"]["2048"]
    a3 = np.linspace(-3.2e-4, 1.55e-4, 200)
    ax.plot(a3 * 1e4, (baseline + gain * a3) * 1e3, color=BLUE, label="Affine prediction")
    ax.axhline(0, color=GRAY, linewidth=0.65, linestyle="--", zorder=0)
    ax.scatter(0, baseline * 1e3, s=26, color=BLUE, label="Zero cubic data", zorder=3)
    ax.scatter(a_star * 1e4, row["cancelled_curvature"] * 1e3, s=34, marker="D",
               color=RUST, label="Tuned integration", zorder=3)
    ax.set_xlabel(r"Incoming cubic coordinate $a_{3,\mathrm{in}}$ ($10^{-4}$)")
    ax.set_ylabel(r"Outgoing $\mathcal{R}_3$ ($10^{-3}$)")
    ax.legend(frameon=False, loc="upper left")
    save(fig, "affine-boundary-cancellation")


def main():
    results = json.loads((ROOT / "data" / "results.json").read_text())
    verification = json.loads((ROOT / "data" / "verification.json").read_text())
    restarts(results["transport"])
    boundary(results["transport"], verification)


if __name__ == "__main__":
    main()
