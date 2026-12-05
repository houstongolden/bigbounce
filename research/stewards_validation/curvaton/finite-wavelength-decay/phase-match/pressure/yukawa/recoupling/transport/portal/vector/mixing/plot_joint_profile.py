"""Plot exact joint and component likelihood differences for the radiation benchmarks."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

CASES = {
    "hidden_bath": ("Hidden fluid, zero direct charge", "#00757b"),
    "budget_mixing": (r"Direct charge $1.36 \times 10^{-10}e$", "#7662a8"),
    "charge_1e9": (r"Direct charge $10^{-9}e$", "#ba512b"),
}

COMPONENTS = {
    "act_dr6_lite": "ACT primary",
    "planck_cut_plik_lite": "Planck cut high ℓ",
    "planck_low_t": "Planck low T",
    "planck_sroll2_low_e": "Planck low E",
    "act_planck_lensing": "ACT + Planck lensing",
    "desi_dr1_bao": "DESI DR1 BAO",
    "dipole_calibration_prior": "Dipole calibration prior",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("figure", type=Path)
    args = parser.parse_args()
    rows = {row["case"]: row for row in json.loads(args.receipt.read_text())["results"]}
    baseline = rows["lcdm"]["chi2_components"]
    positions = np.arange(len(COMPONENTS) + 1)
    fig, ax = plt.subplots(figsize=(8.8, 5.4), layout="constrained")
    for (key, (label, color)), offset, marker in zip(
        CASES.items(), (-0.22, 0, 0.22), ("o", "s", "D"), strict=True
    ):
        case = rows[key]
        values = [case["delta_chi2_exact_vs_lcdm"]] + [
            case["chi2_components"][name] - baseline[name] for name in COMPONENTS
        ]
        ax.scatter(values, positions + offset, color=color, marker=marker, label=label, s=48, zorder=3)
    ax.set_yticks(positions, ["Joint total", *COMPONENTS.values()])
    ax.invert_yaxis()
    ax.axvline(0, color="#5e6871", linewidth=0.9)
    ax.grid(axis="x", color="#ebedf0")
    ax.set_xlabel(r"$\Delta\chi^2$ relative to the matching $\Lambda$CDM fit")
    ax.set_title("Joint likelihood for the three radiation benchmarks", loc="left", pad=14)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), frameon=False,
              ncol=2, fontsize=9)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.savefig(args.figure, dpi=180)


if __name__ == "__main__":
    main()
