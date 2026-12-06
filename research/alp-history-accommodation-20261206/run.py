"""Replay paired ALP draws with a full-history spectator criterion."""
import argparse
import importlib.util
import json
import math
import multiprocessing as mp
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GENERATOR = ROOT / "reproducibility/cosmology/alp_spectator_conditioned_prior_predictive.py"
spec = importlib.util.spec_from_file_location("prior_predictive", GENERATOR)
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
ALP = prior.ALP
START = -math.log(3001)
RECOMBINATION = -math.log(1 + ALP.Z_REC)
OMEGA_M = .315
CUT = prior.OMEGA_SPECTATOR_MAX

def energy_and_background(x, state, ratio):
    background = OMEGA_M * np.exp(-3*x) + 1 - OMEGA_M
    theta, velocity = state
    energy = background * velocity**2 / 6 + 2 * ratio**2 * np.sin(theta/2)**2 / 3
    return energy, background

def trajectory(pair, rtol=1e-7, max_step=math.inf):
    angle, log_mass = pair
    mass = 10.**log_mass
    solution = solve_ivp(ALP._ode_rhs_lna, (START, 0), (angle, 0),
                         args=(mass, ALP.H0_EV, OMEGA_M), method="DOP853",
                         rtol=rtol, atol=rtol*1e-3, dense_output=True, max_step=max_step)
    if not solution.success:
        raise RuntimeError(f"ODE integration failed at {pair}")
    energy, background = energy_and_background(solution.t, solution.y, mass/ALP.H0_EV)
    present = energy[-1] / background[-1]
    lower = float(np.max(energy / background))
    # Field energy and the fiducial H² both decrease with time. Bounding each
    # numerator by its left endpoint and denominator by its right gives an
    # upper envelope, conditional on the accuracy of the solved endpoints.
    upper = float(np.max(energy[:-1] / background[1:]))
    if lower < CUT <= upper:
        for divisions in (2, 8, 32, 128):
            candidates = energy[:-1] / background[1:] >= CUT
            left = solution.t[:-1][candidates]
            right = solution.t[1:][candidates]
            brackets = np.linspace(left, right, divisions+1).T
            refined_e, refined_h = energy_and_background(
                brackets, solution.sol(brackets.ravel()).reshape(2, *brackets.shape), mass/ALP.H0_EV)
            lower = max(lower, float(np.max(refined_e / refined_h)))
            refined_upper = float(np.max(refined_e[:, :-1] / refined_h[:, 1:]))
            # Intervals excluded above already have upper bounds below CUT.
            safe_upper = float(np.max(energy[:-1][~candidates] / background[1:][~candidates], initial=0.))
            upper = max(refined_upper, safe_upper)
            if lower >= CUT or upper < CUT:
                break
    delta = solution.sol(RECOMBINATION)[0] - solution.y[0, -1]
    return float(delta), float(present), lower, upper

def refine_uncertain(angle, mass, rows):
    uncertain = np.where((rows[:, 2] < CUT) & (rows[:, 3] >= CUT))[0]
    for index in uncertain:
        tightened = trajectory((angle[index], mass[index]), rtol=1e-10, max_step=.005)
        rows[index] = tightened
    return len(uncertain)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--draws", type=int, default=prior.N_DRAWS)
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    angle, mass, coupling = prior.generate_draws(args.draws, prior.SEED)
    blocks = []
    with mp.get_context("fork").Pool(args.workers) as pool:
        for begin in range(0, args.draws, 5000):
            end = min(begin+5000, args.draws)
            blocks.extend(pool.map(trajectory, zip(angle[begin:end], mass[begin:end]), chunksize=32))
            print(f"{end} trajectories complete", flush=True)
    trajectories = np.asarray(blocks)
    refined = refine_uncertain(angle, mass, trajectories)
    print(f"{refined} initially uncertain brackets reintegrated", flush=True)
    np.savez_compressed(args.output, angle=angle, log_mass=mass, coupling=coupling,
                        trajectory=trajectories)

if __name__ == "__main__":
    main()
