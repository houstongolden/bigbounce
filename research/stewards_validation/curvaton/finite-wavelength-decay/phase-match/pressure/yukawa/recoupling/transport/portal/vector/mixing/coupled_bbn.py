"""Run the PRyMordial nuclear network with the separate hidden bath coupled to the plasma."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np

from mev import Collision, DEGREES_U1, ElectronBath, RADIATION, T_START, T_STOP, initial_hidden_ratio


PRYM_REVISION = "725d8a8db3ad5ea2630580d825c9d0d69ed76533"
TEMPERATURES_MEV = (3.0, 1.0, 0.7, 0.5, 0.2, 0.1, 0.06, 0.02, 0.005)


def adapt_prym(path):
    source = path.read_text()
    # The dark sector exchanges energy with electrons and positrons. The
    # public generic hook also adds this current to neutrinos, which would
    # double count the energy. The plasma and hidden RHS already have -Q, +Q.
    edits = {
        """                if(PRyMini.NP_thermo_flag):
                    delta_rho_nu += PRyMthermo.delta_rho_NP(Tg,Tnue,Tnumu,T_NP)
""": "",
        "dTNPdt(Tg,Tnue,Tnumu,T_NP)\n                    return y_vec":
            "dTNPdt(Tg,Tnu,Tnu,T_NP)\n                    return y_vec",
        # Keep SciPy's t_eval endpoints bit-identical to its integration span.
        "sol_lnalnT = solve_ivp(dlna,Tini_vec,[np.log(zend/Tend_MeV)],t_eval=np.log(T_sol_vec),":
            "sol_lnalnT = solve_ivp(dlna,Tini_vec,[np.log(zend/Tend_MeV)],t_eval=np.linspace(*Tini_vec,PRyMini.n_sampling),",
        "        # Abundance of a single species of relativistic neutrino x 10^6":
            """        self.thermal_samples = {
            "T_gamma_MeV": Tg_vec,
            "T_nu_MeV": Tnu_vec,
            "elapsed_s": t_vec,
            "T_hidden_MeV": TNP_vec if PRyMini.NP_thermo_flag else np.zeros_like(Tg_vec),
        }
        # Abundance of a single species of relativistic neutrino x 10^6""",
    }
    for before, after in edits.items():
        if source.count(before) != 1:
            raise ValueError(f"Unexpected PRyMordial source at {path}")
        source = source.replace(before, after)
    namespace = {"__name__": "millicharge_prymordial"}
    exec(compile(source, str(path), "exec"), namespace)
    return namespace["PRyMclass"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prym-source", type=Path, required=True)
    parser.add_argument("--charge-history", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--omega-b", type=float, default=0.02237)
    parser.add_argument("--samples", type=int, default=1200)
    parser.add_argument("--weak-samples", type=int, default=50)
    parser.add_argument("--nodes", type=int, default=56)
    parser.add_argument("--additional-charge", type=float, nargs="+", default=[],
                        help="Additional direct charges in units of the electron charge")
    args = parser.parse_args()

    package = args.prym_source.resolve()
    output = args.output.resolve()
    history = args.charge_history.read_bytes()
    revision = subprocess.check_output(["git", "-C", str(package), "rev-parse", "HEAD"], text=True).strip()
    if revision != PRYM_REVISION:
        raise ValueError(f"Expected PRyMordial {PRYM_REVISION}, found {revision}")
    os.chdir(package)
    sys.path.insert(0, str(package))
    from PRyM import PRyM_init as config

    upstream = package / "PRyM/PRyM_main.py"
    solver = adapt_prym(upstream)
    config.T_start = T_START * 1000 * config.MeV_to_Kelvin
    config.Omegabh2 = args.omega_b
    config.eta0b = config.Omegabh2_to_eta0b * args.omega_b
    config.n_sampling = args.samples
    config.sampling_nTOp = args.weak_samples

    bath = ElectronBath()
    collision = Collision(bath, nodes=args.nodes)
    config.Tstart_NP = initial_hidden_ratio(bath) * T_START * 1000
    coefficient = RADIATION * DEGREES_U1
    thermal = json.loads(history)["central"]
    budget = thermal["diagnostic_threshold"]["electric_charge_over_e"]

    scenarios = [("lcdm", False, 0.0), ("hidden_bath", True, 0.0),
                 ("budget_mixing", True, budget), ("charge_1e9", True, 1e-9)]
    tested = {point[2] for point in scenarios}
    labels = {point[0] for point in scenarios}
    for charge in args.additional_charge:
        if not np.isfinite(charge) or charge <= 0 or charge in tested:
            parser.error("Additional charges must be finite, positive and distinct from benchmark charges")
        label = f"scan_{charge:.12g}"
        if label in labels:
            parser.error("Additional charges resolve to the same case label")
        labels.add(label)
        scenarios.append((label, True, charge))
        tested.add(charge)

    results = []
    for label, hidden, charge in scenarios:
        config.NP_thermo_flag = hidden

        def transfer(t_gamma, _t_nue, _t_numu, t_hidden):
            if not charge or t_gamma < T_STOP * 1000:
                return 0.0
            # Collision.current returns the natural-unit current in GeV^5.
            # PRyMordial sources are an energy density in MeV^4 per second.
            return charge**2 * collision.current(t_gamma / 1000, t_hidden / 1000) * (
                1e15 * config.MeV_to_secm1
            )

        if hidden:
            model = solver(lambda t: coefficient * t**4, lambda t: coefficient * t**4 / 3,
                           lambda t: 4 * coefficient * t**3, transfer)
        else:
            model = solver()
        trace = model.thermal_samples
        photon = trace["T_gamma_MeV"]
        if not np.all(np.diff(photon) < 0):
            raise ValueError(f"Non-monotone photon temperature for {label}")
        temperature_scale = photon[-1] * (4 / 11) ** (1 / 3)
        free = 3 * (trace["T_nu_MeV"][-1] / temperature_scale) ** 4
        fluid = (4 * DEGREES_U1 / 7) * (trace["T_hidden_MeV"][-1] / temperature_scale) ** 4
        np.testing.assert_allclose(free + fluid, model.Neff(), rtol=1e-12)
        row = {
            "case": label, "charge_over_e": charge,
            "N_eff": model.Neff(), "N_free_streaming": free, "N_interacting": fluid,
            "late_T_nu_over_T_gamma": trace["T_nu_MeV"][-1] / photon[-1],
            "Y_He_for_recombination": model.YPCMB(),
            "Y_p_nucleon_fraction": model.YPBBN(), "D_over_H": model.DoH(),
            "samples": {
                "T_gamma_MeV": TEMPERATURES_MEV,
                **{key: np.interp(TEMPERATURES_MEV, photon[::-1], values[::-1]).tolist()
                   for key, values in trace.items() if key != "T_gamma_MeV"},
            },
        }
        results.append(row)
        print(label, f"N_eff={model.Neff():.6f}", f"Y_He={model.YPCMB():.7f}",
              f"10^5 D/H={model.DoH()*1e5:.6f}", flush=True)
    output.write_text(json.dumps({
        "PRyMordial_revision": revision,
        "PRyMordial_main_sha256": hashlib.sha256(upstream.read_bytes()).hexdigest(),
        "omega_b": args.omega_b,
        "neutron_lifetime_seconds": float(config.tau_n / config.second),
        "background_samples": args.samples, "weak_rate_samples_per_epoch": args.weak_samples,
        "collision_quadrature_nodes": args.nodes,
        "thermal_history_sha256": hashlib.sha256(history).hexdigest(),
        "initial_T_hidden_over_T_gamma": initial_hidden_ratio(bath),
        "photon_energy_transfer_disabled_below_MeV": T_STOP * 1000,
        "results": results,
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
