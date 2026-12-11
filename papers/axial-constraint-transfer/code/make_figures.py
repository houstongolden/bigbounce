"""Plot the replayed transfer and the background Hamiltonian constraint coefficients."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
import numpy as np

from axial_dhost import BETA, GAMMA, integrate, matter

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
FIGURES = HERE.parent / "figures"
BLUE, ORANGE = "#216185", "#a54825"
STYLE = {
    "font.family": "serif", "font.serif": ["DejaVu Serif"], "font.size": 9,
    "mathtext.fontset": "dejavuserif", "axes.labelsize": 9, "axes.titlesize": 10,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 9,
    "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#4c4c4c", "axes.linewidth": 0.65, "lines.linewidth": 1.5,
}
BRANCHES = (
    ("isotropic", BLUE, "--", "Isotropic"),
    ("one_percent_shear", ORANGE, "-", "1% incoming shear"),
)


def save(fig, name):
    for suffix in ("pdf", "png"):
        options = {"metadata": {"CreationDate": None}} if suffix == "pdf" else {}
        fig.savefig(FIGURES / f"{name}.{suffix}", dpi=300, **options)
    plt.close(fig)


def histories(rows):
    fig, axes = plt.subplots(1, 2, figsize=(7, 2.8), layout="constrained")
    for branch, color, style, label in BRANCHES:
        row = rows[f"{branch}_mixed"][-1]
        phi = row["plot_phi"]
        histories = (
            1e6 * (np.array(row["plot_zeta_for_unit_initial_curvature"]) - 1),
            1e7 * np.array(row["plot_zeta_for_unit_initial_momentum"]),
        )
        for panel, values in zip(axes, histories):
            panel.plot(phi, values, linestyle=style, color=color, label=label)
            panel.axvline(row["phi_pole"], color=color, linestyle=":", linewidth=0.85)
    axes[0].set_title("Unit curvature input", loc="left")
    axes[1].set_title("Unit momentum input", loc="left")
    axes[0].set_ylabel(r"$10^6(\zeta-1)$")
    axes[1].set_ylabel(r"$10^7\zeta$")
    for panel in axes:
        panel.set_xlabel(r"Background field $\phi$")
        panel.xaxis.set_major_locator(MaxNLocator(5))
        panel.yaxis.set_major_locator(MaxNLocator(5))
    axes[0].legend(loc="lower right", frameon=False)
    save(fig, "fig1_crossing_histories")


def constraint(rows, parameters):
    fig, panels = plt.subplots(2, 1, figsize=(3.4, 3.4), sharex=True, layout="constrained")
    phi = np.linspace(-0.013, 0.017, 301)
    for branch, color, style, label in BRANCHES:
        shear = parameters["backgrounds"][branch]["bounce_s"]
        solution = integrate(shear, rtol=5e-13)
        h, y, s, *_ = np.array([solution(t) for t in phi]).T
        x = y**2 / 2
        b = GAMMA * y**3
        g = np.array([matter(t)[0] for t in phi])
        d = h - s - b / 2
        c = x * (1 - g + 2 * BETA * x) + 4 * BETA * x**2 + 3 * h * b + 3 * b**2 / 4
        pole = rows[f"{branch}_mixed"][0]["phi_pole"]
        short_label = "1% shear" if branch == "one_percent_shear" else label
        panels[0].plot(phi, 1e6 * d, color=color, linestyle=style, label=short_label)
        panels[1].plot(phi, 1e3 * c, color=color, linestyle=style,
                       zorder=3 if branch == "isotropic" else 2)
        for ax in panels:
            ax.axvline(pole, color=color, linestyle=":", linewidth=0.85)
    panels[0].axhline(0, color="#555555", linewidth=0.55, zorder=0)
    panels[0].set_ylabel(r"$10^6D$")
    panels[1].set_ylabel(r"$10^3C$")
    panels[1].set_xlabel(r"Background field $\phi$")
    panels[1].set_ylim(bottom=0)
    panels[0].legend(frameon=False, loc="upper left")
    panels[1].xaxis.set_major_locator(MaxNLocator(5))
    save(fig, "fig2_constraint_coefficients")


def scale_dependence(rows):
    fig, ax = plt.subplots(figsize=(3.4, 2.85), layout="constrained")
    for branch, color, style, _ in BRANCHES:
        for correction, marker in (("mixed", "o"), ("x3", "s")):
            data = rows[f"{branch}_{correction}"]
            ax.plot([r["entry_K_over_abs_H"] for r in data],
                    [1e6 * r["regular_transfer_matrix"][1][0] for r in data],
                    color=color, linestyle=style, marker=marker, markersize=4,
                    markerfacecolor="white" if correction == "mixed" else color)
    ax.axhline(0, linewidth=0.55, color="#555555", zorder=0)
    ax.set_xlabel(r"Entry ratio $K_{\mathrm{in}}/|H_{\mathrm{in}}|$")
    ax.set_ylabel(r"$10^6T_{21}$")
    ax.set_ylim(-3, 12)
    ax.legend(handles=[
        Line2D([], [], color=color, linestyle=style, label=label)
        for _, color, style, label in BRANCHES
    ] + [
        Line2D([], [], color="#333333", linestyle="none", marker=marker, label=label,
               markerfacecolor=face, markersize=4)
        for marker, label, face in (("o", "Mixed", "white"), ("s", r"$X^3$", "#333333"))
    ], frameon=False, ncols=2, loc="upper left", handletextpad=0.45, columnspacing=0.9)
    save(fig, "fig3_momentum_transfer")


def main():
    rows = json.loads((DATA / "replay.json").read_text())["results"]
    parameters = json.loads((DATA / "results.json").read_text())["parameters"]
    with plt.rc_context(STYLE):
        histories(rows)
        constraint(rows, parameters)
        scale_dependence(rows)


if __name__ == "__main__":
    main()
