"""Local ACT-lite nuisance and cosmology response, with exact CLASS readback."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
import json
from math import exp
from pathlib import Path
import sys

from act_dr6_cmbonly.act_dr6_cmbonly import ACTDR6CMBonly
import numpy as np
from scipy.optimize import minimize

from act_slice import spectrum

COORDINATES = ("omega_b","omega_cdm","n_s","100*theta_s","ln_A_s")
STEPS = np.array([.0003,.003,.007,.0005,.015])


def configure(parameters, delta):
    result = parameters.copy()
    for index, key in enumerate(COORDINATES):
        if key == "ln_A_s":
            result["A_s"] *= exp(delta[index])
        else:
            result[key] += delta[index]
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--class-bin",type=Path,required=True)
    parser.add_argument("--packages",type=Path,required=True)
    parser.add_argument("--slice",type=Path,required=True)
    parser.add_argument("--slice-spectra",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    directory = args.output.resolve()
    directory.mkdir(parents=True,exist_ok=True)
    sliced = json.loads(args.slice.read_text())
    parameters = sliced["parameters"]
    if "h" in parameters:
        raise ValueError("Use the acoustic-scale-matched slice")
    executable = args.class_bin.resolve()
    with redirect_stdout(sys.stderr):
        likelihood = ACTDR6CMBonly(packages_path=str(args.packages.resolve()))

    slice_spectra = args.slice_spectra or args.slice.parent/"spectra-theta"

    def get(label,hidden=0.,free=0.,varied=parameters,root=slice_spectra):
        return spectrum(executable,root,label,hidden,free,varied)[0]

    def variation(job):
        index,sign = job
        offset = np.zeros(len(STEPS))
        offset[index] = sign*STEPS[index]
        return get(f"response_{index}_{sign}",varied=configure(parameters,offset),root=directory)

    with ThreadPoolExecutor(max_workers=3) as executor:
        trials = list(executor.map(variation,[
            (index,sign) for index in range(len(STEPS)) for sign in (-1,1)
        ]))
    derivatives = {
        field: np.array([
            (trials[2*i+1][field]-trials[2*i][field])/2 for i in range(len(STEPS))
        ])
        for field in ("tt","te","ee")
    }
    rows = []
    for row in sliced["results"]:
        label,hidden,free = row["case"],row["hidden_fluid"],row["additional_free_streaming"]
        base = get(label,hidden,free)

        def objective(values):
            a,p = values[-2:]
            signal = {key:base[key]+values[:-2] @ derivatives[key] for key in base}
            return likelihood.chi_square(signal,a,p)+((a-1)/.003)**2

        bounds = [(-8,8)]*len(STEPS)+[(.5,1.5),(.9,1.1)]
        beginning = np.r_[np.zeros(len(STEPS)),row["A_act"],row["P_act"]]
        fit = minimize(objective,beginning,bounds=bounds,method="L-BFGS-B",
                       options={"ftol":1e-12,"gtol":1e-6})
        if not fit.success:
            raise RuntimeError(f"{label}: {fit.message}")
        adjusted = configure(parameters,STEPS*fit.x[:-2])
        exact = get(f"{label}_profile_readback",hidden,free,varied=adjusted,root=directory)

        def exact_calibration(params):
            a,p = params
            return likelihood.chi_square(exact,a,p)+((a-1)/.003)**2

        calibration = minimize(exact_calibration,fit.x[-2:],method="L-BFGS-B",
                               bounds=[(.5,1.5),(.9,1.1)],options={"ftol":1e-12})
        if not calibration.success:
            raise RuntimeError(f"{label}: {calibration.message}")
        rows.append(dict(
            case=label, chi2_local_response=float(fit.fun),
            chi2_exact_at_profiled_cosmology=float(calibration.fun),
            calibration_A=float(calibration.x[0]),calibration_P=float(calibration.x[1]),
            local_scaled_offsets=fit.x[:-2].tolist(), cosmology=adjusted,
        ))
    for row in rows:
        row["delta_chi2_exact_readback_vs_lcdm"] = (
            row["chi2_exact_at_profiled_cosmology"]-rows[0]["chi2_exact_at_profiled_cosmology"]
        )
    print(json.dumps(dict(
        likelihood="ACT DR6 lite local cosmology response and exact readback",
        varied_coordinates=COORDINATES, central_finite_difference_steps=STEPS.tolist(),
        tau_and_helium_held_fixed=True, selected_bins=sliced["selected_bins"], results=rows,
    ),indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
