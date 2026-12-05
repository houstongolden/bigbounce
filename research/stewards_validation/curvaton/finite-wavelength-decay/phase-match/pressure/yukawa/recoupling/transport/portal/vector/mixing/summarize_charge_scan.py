"""Summarize local joint-likelihood readings along the coupled millicharge scan."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq


def crossings(q, differences):
    """Interpolate only inside adjacent measured brackets, in charge squared."""
    q2 = q**2
    curve = PchipInterpolator(q2, differences, extrapolate=False)
    found = []
    for threshold in (1.0, 4.0):
        for left, right in zip(q2[:-1], q2[1:], strict=True):
            if (curve(left) - threshold) * (curve(right) - threshold) < 0:
                point = np.sqrt(brentq(lambda x: curve(x) - threshold, left, right))
                found.append({
                    "delta_chi2": threshold,
                    "interpolated_charge_over_e": point * 1e-10,
                    "bracket_charge_over_e": (np.sqrt(left) * 1e-10, np.sqrt(right) * 1e-10),
                })
    return curve, found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fit", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--figure", type=Path, required=True)
    parser.add_argument("--checks", type=Path, help="Independent charge evaluations near the contours")
    args = parser.parse_args()
    receipt = json.loads(args.fit.read_text())
    results = receipt["results"]
    lcdm = next(row for row in results if row["case"] == "lcdm")
    model = sorted((row for row in results if row["case"] != "lcdm"),
                   key=lambda row: row["charge_over_e"])
    if model[0]["case"] != "hidden_bath" or any(row["cosmology_bound_hit"] for row in results):
        raise ValueError("A zero-charge reference and interior local fits are required")
    charges = np.array([row["charge_over_e"] * 1e10 for row in model])
    reproducibility = []
    for row in results:
        np.testing.assert_allclose(sum(row["chi2_components"].values()), row["chi2_exact"], atol=1e-9)
        if "chi2_previous_exact" in row:
            reproducibility.append(abs(row["chi2_exact"] - row["chi2_previous_exact"]))

    penalties = np.array([row["chi2_exact"] - model[0]["chi2_exact"] for row in model])
    curve, values = crossings(charges, penalties)
    samples = [
        {
            "case": row["case"], "charge_over_e": row["charge_over_e"],
            "delta_chi2_vs_zero_charge_hidden_bath": loss,
            "delta_chi2_vs_lcdm": row["chi2_exact"] - lcdm["chi2_exact"],
            "exact_minus_local_chi2": row["chi2_exact"] - row["chi2_local_response"],
            "helium_mass_fraction": row["thermal_cosmology"]["YHe"],
            "N_eff": row["thermal_cosmology"]["Neff"],
        }
        for row, loss in zip(model, penalties, strict=True)
    ]
    if args.checks:
        checked = json.loads(args.checks.read_text())["results"]
        null = next(row for row in checked if row["case"] == "hidden_bath")
        if any(row["cosmology_bound_hit"] for row in checked):
            raise ValueError("A contour check reached its local cosmology bounds")
        for point in values:
            charge = point["interpolated_charge_over_e"]
            matches = [row for row in checked if row["case"] not in ("lcdm", "hidden_bath")
                       and np.isclose(row["charge_over_e"], charge, rtol=1e-8, atol=0)]
            if len(matches) != 1:
                raise ValueError(f"Expected one direct evaluation at q/e={charge:.12g}")
            point["checked_charge_over_e"] = matches[0]["charge_over_e"]
            point["checked_delta_chi2"] = matches[0]["chi2_exact"] - null["chi2_exact"]
            point["check_zero_charge_chi2_shift"] = null["chi2_exact"] - model[0]["chi2_exact"]
    args.output.write_text(json.dumps({
        "diagnostic_thresholds": values,
        "maximum_exact_likelihood_change_of_rerun_benchmarks": max(reproducibility),
        "maximum_surrogate_readback_error": max(abs(row["chi2_exact"] - row["chi2_local_response"])
                                                for row in results),
        "samples": samples,
    }, indent=2) + "\n")

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), layout="constrained")
    dense = np.linspace(charges[0], charges[-1], 400)
    for axis, maximum in zip(axes, (charges[-1], 6.8), strict=True):
        axis.plot(dense, curve(dense**2), color="#76a8aa", label="Interpolation in charge squared")
        axis.scatter(charges, penalties, color="#005d64", zorder=3, label="Exact CLASS readback")
        axis.set_xlim(-0.25, maximum + 0.25)
        axis.set_xlabel(r"Direct charge $|q|/e$ ($10^{-10}$ units)")
        axis.grid(axis="y", color="#e7ebef")
        for spine in axis.spines.values():
            spine.set_visible(False)
    axes[0].set_title("Full benchmark range", loc="left")
    axes[0].set_ylabel(r"$\Delta\chi^2$ relative to the zero-charge hidden bath")
    axes[0].legend(loc="upper left", frameon=False, fontsize=8)
    axes[1].set_title("Diagnostic contours", loc="left")
    axes[1].set_ylim(-0.4, max(7.1, min(13, curve(6.8**2))))
    confirmed = [point for point in values if "checked_delta_chi2" in point]
    if confirmed:
        axes[1].scatter([point["checked_charge_over_e"] * 1e10 for point in confirmed],
                        [point["checked_delta_chi2"] for point in confirmed],
                        marker="D", color="#ad6238", label="New evaluations", zorder=4)
        axes[1].legend(loc="upper left", frameon=False, fontsize=8)
    for threshold in (1, 4):
        axes[1].axhline(threshold, color="#ad6238", linewidth=0.8, linestyle="--")
        axes[1].annotate(str(threshold), (0.05, threshold), xytext=(4, 4),
                         textcoords="offset points", color="#834026", fontsize=8)
    fig.savefig(args.figure, dpi=180)


if __name__ == "__main__":
    main()
