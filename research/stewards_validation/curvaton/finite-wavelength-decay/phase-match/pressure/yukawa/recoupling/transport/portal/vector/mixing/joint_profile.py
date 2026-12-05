"""Local joint ACT-lite, Planck, ACT+Planck lensing and DESI BAO profile."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from importlib.metadata import version
import json
import os
from pathlib import Path

from act_dr6_cmbonly import ACTDR6CMBonly, PlanckActCut
from act_dr6_lenslike.act_dr6_lenslike import ACTDR6LensLike, generic_lnlike, pp_to_kk
from classy import Class
from cobaya.likelihoods.bao.desi_2024_bao_all import desi_2024_bao_all
from cobaya.likelihoods.planck_2018_lowl.EE_sroll2 import EE_sroll2
from cobaya.likelihoods.planck_2018_lowl.TT import TT
import numpy as np
from scipy.optimize import minimize

COORDINATES = ("omega_b", "omega_cdm", "n_s", "100*theta_s", "ln_A_s", "tau_reio")
STEPS = np.array([0.0003, 0.003, 0.007, 0.0005, 0.015, 0.008])
SPECTRA = ("tt", "te", "ee", "bb", "pp")
CALIBRATION_BOUNDS = [(0.97, 1.03), (0.9, 1.1)]
BBN_TABLES = {
    "parthenope": "/external/bbn/sBBN_2025.dat",
    "primat": "/external/bbn/sBBN_2025_primat.dat",
}
STANDARD_N_UR = 2.0308
STANDARD_T_NCDM = 0.71611
STANDARD_MASSIVE_EQUIVALENT = (STANDARD_T_NCDM / (4 / 11) ** (1 / 3)) ** 4



def configure(reference, displacement):
    parameters = reference.copy()
    for key, delta in zip(COORDINATES, STEPS * displacement, strict=True):
        if key == "ln_A_s":
            parameters["A_s"] *= np.exp(delta)
        else:
            parameters[key] += delta
    return parameters


def predict(job):
    parameters, hidden, free, temperature_ratio, redshifts, lmax = job
    model = Class()
    parameters = {
        **parameters, "N_idr": hidden,
        "N_ur": STANDARD_N_UR + free - STANDARD_MASSIVE_EQUIVALENT * (temperature_ratio**4 - 1),
        "T_ncdm": STANDARD_T_NCDM * temperature_ratio,
    }
    if not hidden:
        parameters.pop("idr_nature")
    model.set(parameters)
    try:
        model.compute()
        cl = model.lensed_cl(lmax)
        # Cobaya FIRASmuK2 uses the fixed reference conversion, not the input T_cmb.
        cmb_uK2 = (2.7255e6) ** 2
        vector = np.concatenate([
            *(cl[key] * (cmb_uK2 if key != "pp" else 1) for key in SPECTRA),
            model.angular_distance(redshifts), model.Hubble(redshifts), [model.rs_drag()],
        ])
        derived = model.get_current_derived_parameters(["YHe", "Neff", "H0"])
        return vector, {
            **derived, "N_ur": parameters["N_ur"], "T_ncdm": parameters["T_ncdm"],
            "neutrino_temperature_ratio": temperature_ratio, "N_idr": hidden,
            "omega_ncdm_today": model.Omega_nu() * model.h()**2,
        }
    finally:
        model.struct_cleanup()
        model.empty()


class Prediction:
    def __init__(self, lmax, redshifts):
        self.ell = np.arange(lmax + 1)
        self.ell_factor = self.ell * (self.ell + 1) / (2 * np.pi)
        self.redshifts = redshifts

    def set(self, vector):
        size = len(self.ell)
        cls = np.split(vector[:size * len(SPECTRA)], len(SPECTRA))
        self.raw_cl = {"ell": self.ell, **dict(zip(SPECTRA, cls, strict=True))}
        self.distance, self.hubble = np.split(vector[size * len(SPECTRA):-1], 2)
        self.rdrag = vector[-1]

    def get_Cl(self, ell_factor=False, units="FIRASmuK2"):
        if units != "FIRASmuK2":
            raise ValueError(units)
        if not ell_factor:
            return self.raw_cl
        return {
            "ell": self.ell,
            **{key: self.raw_cl[key] * self.ell_factor for key in SPECTRA if key != "pp"},
            "pp": self.raw_cl["pp"] * (2 * np.pi) * self.ell_factor**2,
        }

    def get_angular_diameter_distance(self, z):
        return self.distance[self.indices(z)]

    def get_Hubble(self, z, units):
        if units not in ("1/Mpc", "km/s/Mpc"):
            raise ValueError(units)
        return self.hubble[self.indices(z)] * (299792.458 if units == "km/s/Mpc" else 1)

    def indices(self, z):
        # Cobaya uses length-one arrays even for scalar redshift requests.
        indices = np.searchsorted(self.redshifts, np.atleast_1d(z))
        if not np.all(self.redshifts[indices] == z):
            raise ValueError(f"Unexpected BAO redshift {z}")
        return indices

    def get_param(self, name):
        if name != "rdrag":
            raise ValueError(name)
        return self.rdrag


def fit(objective, start, bounds):
    start = np.asarray(start, dtype=float)
    # Scale the calibration coordinates so a line-search step cannot jump over
    # the small region supported by the low-multipole likelihood tables.
    scale = np.ones_like(start)
    scale[-2:] = (0.003, 0.01)
    limits = [(lo / step, hi / step) for (lo, hi), step in zip(bounds, scale, strict=True)]
    zero = objective(start)
    if not np.isfinite(zero):
        raise ValueError("Non-finite likelihood at fit start")

    def shifted(x):
        value = objective(x * scale) - zero
        return value if np.isfinite(value) else 1e8

    if len(start) > 2:
        result = minimize(shifted, start / scale, jac="3-point", method="L-BFGS-B",
                          bounds=limits, options={"ftol": 1e-10, "gtol": 2e-5, "maxiter": 500})
        if result.success and result.fun <= 1e-7:
            return result.x * scale
    result = minimize(shifted, start / scale, method="Powell", bounds=limits,
                      options={"ftol": 1e-9, "xtol": 1e-6, "maxiter": 300})
    if not result.success or not np.isfinite(result.fun) or result.fun > 1e-7:
        raise RuntimeError(f"{result.message}: objective change {result.fun}")
    return result.x * scale


def load_bbn_grid(paths, cases):
    """Load a matched-density grid from separate coupled-network runs."""
    grid = sorted((json.loads(path.read_text()) for path in paths), key=lambda row: row["omega_b"])
    baryon = np.array([row["omega_b"] for row in grid])
    if len(grid) < 2 or not np.all(np.diff(baryon) > 0):
        raise ValueError("The network grid needs distinct baryon densities")
    provenance_keys = (
        "PRyMordial_revision", "PRyMordial_main_sha256", "thermal_history_sha256",
        "neutron_lifetime_seconds", "background_samples", "weak_rate_samples_per_epoch",
        "collision_quadrature_nodes", "initial_T_hidden_over_T_gamma",
        "photon_energy_transfer_disabled_below_MeV",
    )
    for key in provenance_keys:
        if any(row[key] != grid[0][key] for row in grid):
            raise ValueError(f"The network grid differs in {key}")
    labels = [label for label, _, _ in cases]
    tables = [{row["case"]: row for row in entry["results"]} for entry in grid]
    fields = ("Y_He_for_recombination", "N_interacting", "N_free_streaming", "late_T_nu_over_T_gamma")
    values = {
        label: np.array([[table[label][field] for field in fields] for table in tables])
        for label in labels
    }
    if not all(np.isfinite(table).all() for table in values.values()):
        raise ValueError("Non-finite network result")

    def interpolate(label, density):
        if not baryon[0] <= density <= baryon[-1]:
            raise ValueError(f"Network grid does not bracket omega_b={density}")
        helium, fluid, free, temperature = [
            np.interp(density, baryon, column) for column in values[label].T
        ]
        standard_temperature = np.interp(density, baryon, values["lcdm"][:, -1])
        excess_free = free - (STANDARD_N_UR + STANDARD_MASSIVE_EQUIVALENT)
        return helium, fluid, excess_free, temperature / standard_temperature

    return baryon.tolist(), interpolate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packages", type=Path, required=True)
    parser.add_argument("--slice", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--without-lensing", action="store_true")
    helium_options = parser.add_mutually_exclusive_group()
    helium_options.add_argument("--helium-bbn", choices=BBN_TABLES,
                                help="Use the CLASS expansion-only BBN consistency table")
    helium_options.add_argument("--coupled-bbn-grid", type=Path, nargs="+",
                                help="Interpolate the helium and radiation from coupled BBN receipts")
    parser.add_argument("--charge-history", type=Path,
                        help="Use the late thermal history to rescale the massive neutrino")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--points-only", action="store_true")
    mode.add_argument("--refine-from", type=Path,
                      help="Recenter and recompute each local response around an exact receipt")
    mode.add_argument("--scan-from", type=Path,
                      help="Fit additional charges in the network grid, starting from the benchmark fit")
    parser.add_argument("--scan-charge", nargs="+", type=float,
                        help="In a check run, fit only these charges and the two zero-charge references")
    args = parser.parse_args()
    if args.scan_charge and not args.scan_from:
        parser.error("--scan-charge requires --scan-from")
    if args.scan_from and not args.coupled_bbn_grid:
        parser.error("A charge scan requires a coupled BBN grid")
    if args.coupled_bbn_grid and args.charge_history:
        parser.error("The coupled BBN grid already includes neutrino heating")
    os.environ.setdefault("OMP_NUM_THREADS", "2")
    packages = str(args.packages.resolve())
    sliced = json.loads(args.slice.read_text())
    reference = {key: value for key, value in sliced["parameters"].items()
                 if key not in ("headers", "format")}
    if "100*theta_s" not in reference or "h" in reference:
        raise ValueError("Use the acoustic-scale-matched slice")
    if reference["T_cmb"] != 2.72548:
        raise ValueError("This release configuration uses fixed FIRAS temperature")

    planck_options = {"dataset_params": {"use_cl": "tt te ee",
                                         "lmin_cuts": "0 0 0",
                                         "lmax_cuts": "1000 600 600"}}
    bao = desi_2024_bao_all(packages_path=packages)
    components = {
        "act_dr6_lite": ACTDR6CMBonly(packages_path=packages),
        "planck_low_t": TT(packages_path=packages),
        "planck_sroll2_low_e": EE_sroll2(packages_path=packages),
        "planck_cut_plik_lite": PlanckActCut(planck_options, packages_path=packages),
        "desi_dr1_bao": bao,
    }
    if not args.without_lensing:
        lensing_options = {"lens_only": False, "lmax": 4000, "variant": "actplanck_baseline"}
        components["act_planck_lensing"] = ACTDR6LensLike(lensing_options, packages_path=packages)

    redshifts = np.unique(bao.data["z"])
    lmax = max(max(item.get_requirements().get("Cl", {}).values(), default=0)
               for item in components.values())
    prediction = Prediction(lmax, redshifts)
    for component in components.values():
        component.provider = prediction

    lensing = components.get("act_planck_lensing")
    theory_size = (lmax + 1) * len(SPECTRA) + 2 * len(redshifts) + 1

    def attach_lensing_bandpowers(theory):
        if lensing is None:
            return theory
        if lensing.limber or lensing.act_calib or lensing.varying_cmb_alens:
            raise ValueError("The local lensing response requires the release's affine corrections")
        prediction.set(theory)
        raw = prediction.get_Cl()
        ell = raw["ell"]
        release_logp, bands = generic_lnlike(
            lensing.data, ell, pp_to_kk(raw["pp"], ell), ell,
            cl_tt=raw["tt"], cl_te=raw["te"], cl_ee=raw["ee"], cl_bb=raw["bb"],
            trim_lmax=lensing.trim_lmax, return_theory=True,
            do_norm_corr=not lensing.act_cmb_rescale, act_calib=lensing.act_calib,
            no_actlike_cmb_corrections=lensing.no_actlike_cmb_corrections,
        )
        np.testing.assert_allclose(release_logp, lensing.logp(), rtol=1e-10)
        return np.r_[theory, bands]

    def chi2(theory, calibration, interpolate_low_e=False):
        prediction.set(theory[:theory_size])
        a, p = calibration
        nuisance = {"A_act": a, "P_act": p, "A_planck": a}
        result = {key: -2 * item.logp(**nuisance) for key, item in components.items()
                  if item is not lensing or not interpolate_low_e}
        if lensing is not None and interpolate_low_e:
            residual = lensing.data["data_binned_clkk"] - theory[theory_size:]
            result["act_planck_lensing"] = residual @ lensing.data["cinv"] @ residual
        if interpolate_low_e:
            low_e = components["planck_sroll2_low_e"]
            # Interpolate the same table during optimization. Read back the native
            # stepwise release likelihood at the final CLASS spectrum.
            indices = prediction.get_Cl(ell_factor=True)["ee"][2:30] / (a**2 * low_e._stepEE)
            table = low_e.probEE
            if np.any(indices < 0) or np.any(indices >= len(table) - 1):
                return {**result, "planck_sroll2_low_e": np.inf}
            left = indices.astype(int)
            columns = np.arange(table.shape[1])
            weight = indices - left
            result["planck_sroll2_low_e"] = -2 * np.sum(
                (1 - weight) * table[left, columns] + weight * table[left + 1, columns]
            )
        result["dipole_calibration_prior"] = ((a - 1) / 0.003) ** 2
        return result

    def total(theory, calibration):
        return sum(chi2(theory, calibration, interpolate_low_e=True).values())

    rows = []
    cases = [(item["case"], item["hidden_fluid"], item["additional_free_streaming"])
             for item in sliced["results"]]
    charges = {}
    if args.scan_from:
        grid_entries = [json.loads(path.read_text()) for path in args.coupled_bbn_grid]
        by_case = [{row["case"]: row for row in grid["results"]} for grid in grid_entries]
        charges = {label: row["charge_over_e"] for label, row in by_case[0].items()}
        if any({label: row["charge_over_e"] for label, row in grid.items()} != charges
               for grid in by_case):
            raise ValueError("Each baryon density must contain the same charge scan")
        pivot_index = np.argmin([abs(grid["omega_b"] - reference["omega_b"]) for grid in grid_entries])
        pivot_rows = by_case[pivot_index]
        extra_labels = set(charges) - {label for label, _, _ in cases}
        for label in sorted(extra_labels, key=charges.get):
            point = pivot_rows[label]
            cases.append((label, point["N_interacting"],
                          point["N_free_streaming"] - pivot_rows["lcdm"]["N_free_streaming"]))
        if args.scan_charge:
            chosen = set(args.scan_charge)
            if not chosen <= set(charges.values()) or min(chosen) <= 0:
                raise ValueError("Each selected charge must be positive and present in the network")
            cases = [case for case in cases if case[0] in ("lcdm", "hidden_bath")
                     or charges[case[0]] in chosen]
    center = np.zeros(len(STEPS))

    temperature_ratios = {label: 1.0 for label, _, _ in cases}
    if args.charge_history:
        thermal = json.loads(args.charge_history.read_text())["central"]
        by_charge = {row["electric_charge_over_e"]: row for row in thermal["charge_examples"]}
        zero = by_charge[0.0]["free_streaming_N_eff"]
        thermal_cases = {"lcdm": None, "hidden_bath": by_charge[0.0],
                         "budget_mixing": thermal["diagnostic_threshold"], "charge_1e9": by_charge[1e-9]}
        for label, hidden, free in cases:
            point = thermal_cases[label]
            if point is not None:
                np.testing.assert_allclose(hidden, point["hidden_delta_N_eff"], atol=1e-9)
                np.testing.assert_allclose(free, point["free_streaming_N_eff"] - zero, atol=1e-9)
                temperature_ratios[label] = (point["free_streaming_N_eff"] / zero) ** 0.25

    case_references = [reference] * len(cases)
    previous_rows = {}
    initialization = args.refine_from or args.scan_from
    if initialization:
        previous = json.loads(initialization.read_text())
        previous_rows = {row["case"]: row for row in previous["results"]}
        case_references = []
        if previous["reference"] != reference:
            raise ValueError("The refinement requires the same benchmark reference")
        for label, hidden, free in cases:
            if label not in previous_rows and args.scan_from:
                anchor_labels = (set(previous_rows) & set(charges) - {"lcdm"} if args.scan_charge
                                 else {"hidden_bath", "charge_1e9"})
                anchors = sorted((charges[key]**2, previous_rows[key]["cosmology"])
                                 for key in anchor_labels)
                squared = [value for value, _ in anchors]
                start = {
                    key: float(np.interp(charges[label]**2, squared, [row[key] for _, row in anchors]))
                    for key in anchors[0][1]
                }
                case_references.append({**reference, **start})
                continue
            row = previous_rows[label]
            if (row["N_idr"], row["delta_N_ur"]) != (hidden, free):
                raise ValueError(f"Radiation components changed for {label}")
            case_references.append({**reference, **row["cosmology"]})

    grid_densities, coupled_bbn = (load_bbn_grid(args.coupled_bbn_grid, cases)
                                  if args.coupled_bbn_grid else (None, None))

    def class_job(index, offset):
        label, hidden, free = cases[index]
        parameters = configure(case_references[index], offset)
        temperature_ratio = temperature_ratios[label]
        if args.helium_bbn:
            parameters.update({"YHe": "BBN", "sBBN file": BBN_TABLES[args.helium_bbn]})
        elif coupled_bbn:
            parameters["YHe"], hidden, free, temperature_ratio = coupled_bbn(
                label, parameters["omega_b"]
            )
        return parameters, hidden, free, temperature_ratio, redshifts, lmax

    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        print(f"CLASS predict lmax={lmax} over {len(cases)} cases", flush=True)
        starting = list(pool.map(predict, [class_job(index, center) for index in range(len(cases))]))
        bases = [attach_lensing_bandpowers(theory) for theory, _ in starting]
        derivatives = [None] * len(cases)
        if not args.points_only:
            unit_offsets = np.eye(len(STEPS))
            if initialization:
                # The centers are already close to the optima. Use smaller one-sided
                # steps and an independent finite-difference response for each case.
                jobs = [class_job(index, 0.3 * offset)
                        for index in range(len(cases)) for offset in unit_offsets]
                trials = np.array([attach_lensing_bandpowers(theory)
                                   for theory, _ in pool.map(predict, jobs)])
                derivatives = [(trial - base) / 0.3
                               for trial, base in zip(np.split(trials, len(bases)), bases, strict=True)]
            else:
                jobs = [class_job(0, sign * offset)
                        for offset in unit_offsets for sign in (-1, 1)]
                trials = np.array([attach_lensing_bandpowers(theory)
                                   for theory, _ in pool.map(predict, jobs)])
                derivatives = [(trials[1::2] - trials[::2]) / 2] * len(cases)

        offsets, calibrations, local_values = [], [], []
        radius = 2 if initialization else 7
        for case, base, derivative in zip(cases, bases, derivatives, strict=True):
            print(f"Local fit for {case[0]}", flush=True)
            fitted_cal = fit(lambda cal: total(base, cal), [1, 1], CALIBRATION_BOUNDS)
            if derivative is None:
                offsets.append(center)
                calibrations.append(fitted_cal)
                local_values.append(total(base, fitted_cal))
                continue
            bounds = [(-radius, radius)] * len(STEPS) + CALIBRATION_BOUNDS
            fitted = fit(lambda x: total(base + x[:-2] @ derivative, x[-2:]),
                         np.r_[center, fitted_cal], bounds)
            offsets.append(fitted[:-2])
            calibrations.append(fitted[-2:])
            local_values.append(total(base + fitted[:-2] @ derivative, fitted[-2:]))

        jobs = [class_job(i, offset) for i, offset in enumerate(offsets)]
        results = starting if args.points_only else list(pool.map(predict, jobs))
        exact = [attach_lensing_bandpowers(theory) for theory, _ in results]
        for i, ((label, hidden, free), theory, offset, cal, predicted) in enumerate(
            zip(cases, exact, offsets, calibrations, local_values, strict=True)
        ):
            if not args.points_only:
                cal = fit(lambda x: total(theory, x), cal, CALIBRATION_BOUNDS)
            prediction.set(theory[:theory_size])
            bao_predictions = [float(bao.theory_fun(obs.z, obs.observable)[0])
                               for obs in bao.data.itertuples()]
            decomposition = chi2(theory, cal)
            np.testing.assert_allclose(decomposition["desi_dr1_bao"], -2 * bao.logpdf(bao_predictions))
            measured = sum(decomposition.values())
            fitted_cosmology = configure(case_references[i], offset)
            row = {
                "case": label, "N_idr": hidden, "delta_N_ur": free,
                "cosmology": {key: fitted_cosmology[key] for key
                              in (*COORDINATES[:-2], "A_s", "tau_reio")},
                "A_act_and_A_planck": cal[0], "P_act": cal[1],
                "thermal_cosmology": results[i][1],
                "bao_predictions_in_release_order": bao_predictions,
                "chi2_components": decomposition, "chi2_local_response": predicted,
                "chi2_exact": measured,
                "delta_chi2_exact_vs_lcdm": measured - (rows[0]["chi2_exact"] if i else measured),
                "cosmology_bound_hit": bool(np.any(np.abs(offset) >= radius - 0.001)),
            }
            if charges:
                row["charge_over_e"] = charges[label]
            if label in previous_rows:
                row["chi2_previous_exact"] = previous_rows[label]["chi2_exact"]
            rows.append(row)
            print(f"{label}: chi2={measured:.5f}, local={predicted:.5f}", flush=True)

    method = "shared LCDM response, exact theory readback"
    if args.points_only:
        method = "fixed cosmology"
    elif args.scan_from:
        method = "charge scan with case-specific responses and exact theory readback"
    elif args.refine_from:
        method = "recentered case-specific responses, exact theory readback"
    args.output.write_text(json.dumps({
        "method": method,
        "reference": reference, "lmax_used_by_likelihoods": lmax,
        "helium_bbn_table": BBN_TABLES[args.helium_bbn] if args.helium_bbn else None,
        "rescale_massive_neutrino_temperature": bool(args.charge_history or grid_densities),
        "coupled_bbn_grid_omega_b": grid_densities,
        "varied_coordinates": [] if args.points_only else COORDINATES,
        "response_steps": [] if args.points_only else STEPS.tolist(),
        "packages": {name: version(name) for name in ("classy", "cobaya", "act-dr6-lenslike",
                                                     "act-dr6-cmbonly")},
        "results": rows,
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
