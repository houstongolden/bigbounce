"""Evaluate a conditional ACT DR6 lite likelihood for the calculated radiation split."""

import argparse
from contextlib import redirect_stdout
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from act_dr6_cmbonly.act_dr6_cmbonly import ACTDR6CMBonly
import numpy as np
from scipy.optimize import minimize

CLASS_PARAMETERS = dict(
    h=.6736, omega_b=.02237, omega_cdm=.1200, n_s=.9649, tau_reio=.0544,
    A_s=2.0989e-9, N_ncdm=1, m_ncdm=.06, YHe=.245, T_cmb=2.72548,
    lensing="yes", output="tCl,pCl,lCl", non_linear="halofit", l_max_scalars=10000,
    idr_nature="fluid", format="class", headers="yes",
)
HERE = Path(__file__).resolve().parent


def spectrum(executable, directory, name, hidden, extra_free, parameters):
    root = directory/f"{name}_"
    ini = directory/f"{name}.ini"
    # CLASS segregates one massive eigenstate from the ultrarelativistic neutrinos.
    values = {**parameters, "N_ur":2.0308+extra_free, "N_idr":hidden, "root":root}
    expected_ini = "".join(f"{key} = {value}\n" for key,value in values.items())
    actual = Path(str(root)+"00_cl_lensed.dat")
    if actual.exists():
        if ini.read_text() != expected_ini:
            raise ValueError(f"Cached CLASS spectrum disagrees with {ini}")
    else:
        ini.write_text(expected_ini)
        runtime_env = {**os.environ,"OMP_NUM_THREADS":"2","OPENBLAS_NUM_THREADS":"1"}
        log = directory/f"{name}.log"
        with log.open("w") as run:
            subprocess.run([str(executable),str(ini)],cwd=executable.parent,check=True,
                           env=runtime_env,stdout=run,stderr=subprocess.STDOUT)
    rows = np.loadtxt(actual)
    ell = rows[:,0].astype(int)
    np.testing.assert_array_equal(ell,np.arange(2,ell[-1]+1))
    # CLASS format lensed output starts TT, EE, TE (after BB); it gives D_ell/T_CMB^2.
    header = actual.read_text().splitlines()[:15]
    if not any("TT" in line and "EE" in line and "TE" in line for line in header):
        raise ValueError("CLASS lensed CMB column header not found")
    names = [name.lower() for name in next(
        line for line in header if ":TT" in line and ":EE" in line
    ).split() if ":" in name]
    columns = {name.split(":")[1]: int(name.split(":")[0])-1 for name in names}
    outputs = {
        field: np.r_[0.,0.,rows[:,columns[field]]]*(CLASS_PARAMETERS["T_cmb"]*1e6)**2
        for field in ("tt","te","ee")
    }
    return outputs,dict(
        hidden_fluid=hidden,additional_free_streaming=extra_free,
        class_input_sha256=hashlib.sha256(ini.read_bytes()).hexdigest(),
        lensed_spectra_sha256=hashlib.sha256(actual.read_bytes()).hexdigest(),
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--class-bin",type=Path,required=True)
    parser.add_argument("--packages",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--matched-acoustic-scale",action="store_true")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True,exist_ok=True)
    with redirect_stdout(sys.stderr):
        likelihood = ACTDR6CMBonly(packages_path=str(args.packages.resolve()))
    parameters = CLASS_PARAMETERS.copy()
    if args.matched_acoustic_scale:
        parameters.pop("h")
        parameters["100*theta_s"] = 1.0411
    thermal = json.loads((HERE/"mixing-results.json").read_text())["central"]
    baseline_hidden = thermal["input_hidden_delta_N_eff"]
    q_target = thermal["diagnostic_threshold"]
    no_charge = thermal["checks"]["no_mixing"]
    higher = thermal["charge_examples"][-1]
    configs = [
        ("lcdm",0.,0.),
        ("hidden_bath",baseline_hidden,0.),
        ("budget_mixing",q_target["hidden_delta_N_eff"],q_target["additional_free_streaming_radiation"]),
        ("charge_1e9",higher["hidden_delta_N_eff"],higher["free_streaming_N_eff"]-no_charge["free_streaming_N_eff"]),
    ]
    results = []
    for label,hidden,free in configs:
        cmb, provenance = spectrum(args.class_bin.resolve(),output,label,hidden,free,parameters)

        def objective(params):
            a,p = params
            return likelihood.chi_square(cmb,a,p)+((a-1)/.003)**2

        fit = minimize(objective,[1.,1.],method="L-BFGS-B",bounds=[(.5,1.5),(.9,1.1)],
                       options={"ftol":1e-12})
        assert fit.success, fit.message
        result = dict(
            case=label,chi2_fixed_calibration=float(likelihood.chi_square(cmb,1.,1.)),
            chi2_profiled_calibration_plus_dipole_prior=float(fit.fun),
            A_act=float(fit.x[0]),P_act=float(fit.x[1]),**provenance,
        )
        results.append(result)
    for row in results:
        row["delta_chi2_profiled_vs_lcdm"] = (
            row["chi2_profiled_calibration_plus_dipole_prior"] -
            results[0]["chi2_profiled_calibration_plus_dipole_prior"]
        )
    data_path = args.packages/"data/ACTDR6CMBonly/v1.0/dr6_data_cmbonly.fits"
    print(json.dumps(dict(
        parameters=parameters,
        class_executable_sha256=hashlib.sha256(args.class_bin.read_bytes()).hexdigest(),
        data_sha256=hashlib.sha256(data_path.read_bytes()).hexdigest(),
        likelihood="ACT DR6 lite TT/TE/EE, conditional cosmology, calibration profiled",
        selected_bins=sum(len(entry["idx"]) for entry in likelihood.spec_meta),
        results=results,
    ),indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
