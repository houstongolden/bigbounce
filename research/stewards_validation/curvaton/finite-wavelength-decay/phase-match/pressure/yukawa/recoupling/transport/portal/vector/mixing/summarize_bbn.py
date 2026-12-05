"""Verify and visualize the coupled BBN and exact joint-likelihood comparisons."""

import argparse
import json
from pathlib import Path

from classy import Class
import matplotlib.pyplot as plt
import numpy as np

from joint_profile import BBN_TABLES, STANDARD_N_UR


def read(path):
    return json.loads(path.read_text())


def table_helium(reference, case):
    parameters = {
        "h": 0.68, "omega_b": reference, "omega_cdm": 0.12,
        "N_ncdm": 1, "m_ncdm": 0.06, "N_ur": STANDARD_N_UR + case["delta_N_ur"],
        "N_idr": case["N_idr"], "YHe": "BBN", "sBBN file": BBN_TABLES["primat"],
    }
    if case["N_idr"]:
        parameters["idr_nature"] = "fluid"
    model = Class()
    model.set(parameters)
    try:
        model.compute(["thermodynamics"])
        return model.get_current_derived_parameters(["YHe"])["YHe"]
    finally:
        model.struct_cleanup()
        model.empty()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    folder = args.folder
    nominal = read(folder / "nominal.json")
    refined = read(folder / "refined.json")
    grid = [read(folder / "omega-0.0215.json"), nominal, read(folder / "omega-0.0245.json")]
    fits = {key: read(folder / f"joint-bbn-{key}.json")["results"]
            for key in ("only", "cooled", "network")}
    fixed = read(folder.parent / "joint-profile.json")["results"]
    baryon = [entry["omega_b"] for entry in grid]
    rows = []
    for i, case in enumerate(nominal["results"]):
        network = fits["network"][i]
        if network["case"] != case["case"] or network["cosmology_bound_hit"]:
            raise ValueError("Joint fit did not remain within the matched local intervals")
        density = network["cosmology"]["omega_b"]

        def interpolate(field):
            return np.interp(density, baryon, [entry["results"][i][field] for entry in grid])

        helium = interpolate("Y_He_for_recombination")
        radiation = interpolate("N_eff")
        exact = network["thermal_cosmology"]
        np.testing.assert_allclose(exact["YHe"], helium, atol=2e-12, rtol=0)
        # CLASS integrates the massive distribution numerically. Our analytic
        # subtraction convention thus differs from its exact early moment by ppm.
        np.testing.assert_allclose(exact["Neff"], radiation, atol=5e-6, rtol=0)
        fine = refined["results"][i]
        rows.append({
            "case": case["case"], "omega_b_reference": nominal["omega_b"],
            "YHe_PRIMAT_at_reference": table_helium(nominal["omega_b"], network),
            "YHe_coupled_at_reference": case["Y_He_for_recombination"],
            "D_over_H_at_reference": case["D_over_H"],
            "YHe_coupled_at_joint_fit": helium,
            "D_over_H_at_joint_fit": interpolate("D_over_H"),
            "N_eff_coupled_at_joint_fit": radiation,
            "omega_b_joint_fit": density,
            "delta_chi2": {
                "fixed": fixed[i]["delta_chi2_exact_vs_lcdm"],
                **{key: values[i]["delta_chi2_exact_vs_lcdm"] for key, values in fits.items()},
            },
            "YHe_refined_minus_nominal": fine["Y_He_for_recombination"] - case["Y_He_for_recombination"],
            "D_over_H_refined_minus_nominal": fine["D_over_H"] - case["D_over_H"],
            "N_eff_refined_minus_nominal": fine["N_eff"] - case["N_eff"],
        })
    (folder / "comparison.json").write_text(json.dumps(rows, indent=2) + "\n")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained")
    coords = np.arange(len(rows))
    labels = (r"$\Lambda$CDM", "Hidden bath", r"$1.36\times10^{-10}e$", r"$10^{-9}e$")
    specifications = [
        (-0.24, "fixed", "Fixed helium", "#526784", "o"),
        (-0.08, "only", "PRIMAT table", "#9c6339", "s"),
        (0.08, "cooled", "PRIMAT + warmed neutrinos", "#7662a8", "D"),
        (0.24, "network", "Coupled reaction network", "#00757b", "^"),
    ]
    for shift, key, label, color, marker in specifications:
        axes[0].scatter(coords + shift, [row["delta_chi2"][key] for row in rows],
                        color=color, marker=marker, label=label, zorder=3)
    axes[0].set_ylabel(r"Joint $\Delta\chi^2$ relative to $\Lambda$CDM")
    axes[0].set_title("Fit to CMB, lensing, and BAO", loc="left")
    axes[0].legend(loc="upper left", frameon=False, fontsize=8)
    axes[1].scatter(coords - 0.09, [row["YHe_PRIMAT_at_reference"] for row in rows],
                    marker="s", color="#9c6339", label="PRIMAT table", zorder=3)
    axes[1].scatter(coords + 0.09, [row["YHe_coupled_at_reference"] for row in rows],
                    marker="^", color="#00757b", label="Coupled reaction network", zorder=3)
    axes[1].set_ylabel("Helium mass fraction for recombination")
    axes[1].set_title(r"Helium at fixed $\omega_b=0.02237$", loc="left")
    axes[1].legend(loc="upper left", frameon=False, fontsize=8)
    for axis in axes:
        axis.set_xticks(coords, labels)
        axis.set_xlim(-0.43, 3.43)
        axis.grid(axis="y", color="#ebedf0")
        for spine in axis.spines.values():
            spine.set_visible(False)
    fig.savefig(folder / "helium-likelihood.png", dpi=180)


if __name__ == "__main__":
    main()
