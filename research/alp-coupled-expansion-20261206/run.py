"""Couple the same axion-like field to homogeneous Friedmann expansion."""
import argparse
import importlib.util
import math
import multiprocessing as mp
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "alp-history-accommodation-20261206"
spec = importlib.util.spec_from_file_location("fixed_background", PREVIOUS / "run.py")
baseline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baseline)
ALP, CUT = baseline.ALP, baseline.CUT
OMEGA_M = baseline.OMEGA_M
VACUUM = 1 - OMEGA_M

def density(theta, momentum, mass_ratio):
    """ALP density divided by 3 M_Pl² H_ref², with f_a = M_Pl."""
    return momentum**2/6 + (2/3)*mass_ratio**2*np.sin(theta/2)**2

def other(x, vacuum, radiation=0.):
    return OMEGA_M*np.exp(-3*x) + vacuum + radiation*np.exp(-4*x)

def trajectory(pair, vacuum=VACUUM, rtol=1e-7, max_step=math.inf, radiation=0.):
    angle, log_mass = pair
    ratio = 10.**log_mass / ALP.H0_EV

    def rhs(x, state):
        theta, momentum = state
        energy = momentum*momentum/6 + (2/3)*ratio*ratio*math.sin(theta/2)**2
        expansion = math.sqrt(OMEGA_M*math.exp(-3*x)+vacuum+radiation*math.exp(-4*x)+energy)
        return momentum/expansion, -3*momentum-ratio*ratio*math.sin(theta)/expansion

    solution = solve_ivp(rhs, (baseline.START, 0.), (angle, 0.), method="DOP853",
                         rtol=rtol, atol=rtol*1e-3, dense_output=True, max_step=max_step)
    if not solution.success:
        raise RuntimeError(f"Coupled trajectory failed at {pair}")
    energy = density(*solution.y, ratio)
    full = other(solution.t, vacuum, radiation)+energy
    today_fraction = energy[-1]/full[-1]
    lower = float(np.max(energy/full))
    upper = float(np.max(energy[:-1]/full[1:]))
    # Both the homogeneous scalar density and total density are nonincreasing.
    # Bound ratios on intervals where endpoint samples cannot decide the cut.
    if lower < CUT <= upper:
        unclear = energy[:-1]/full[1:] >= CUT
        remaining_upper = np.max(energy[:-1][~unclear]/full[1:][~unclear], initial=0.)
        left, right = solution.t[:-1][unclear], solution.t[1:][unclear]
        for n in (2, 8, 32, 128):
            grid = np.linspace(left, right, n+1).T
            th, vel = solution.sol(grid.ravel()).reshape(2,*grid.shape)
            e_sub = density(th, vel, ratio)
            full_sub = other(grid, vacuum, radiation)+e_sub
            lower = max(lower,float(np.max(e_sub/full_sub)))
            upper = max(float(remaining_upper),float(np.max(e_sub[:, :-1]/full_sub[:, 1:])))
            if lower >= CUT or upper < CUT:
                break
    delta = float(solution.sol(baseline.RECOMBINATION)[0]-solution.y[0,-1])
    return delta, float(today_fraction), lower, upper, float(np.sqrt(full[-1]))

def match_h0(pair, radiation=0.):
    """For the selected fixed-background hits, adjust vacuum while fixing dust."""
    def residual(vacuum):
        return trajectory(pair, vacuum=vacuum, rtol=1e-9, radiation=radiation)[-1]**2-1
    vacuum = brentq(residual, 0., VACUUM-radiation+1e-9, xtol=1e-9)
    return vacuum, trajectory(pair, vacuum=vacuum, rtol=1e-9, max_step=.02, radiation=radiation)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixed", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    with np.load(args.fixed) as data:
        inputs = dict(data)
    fixed = inputs["trajectory"]
    pairs = list(zip(inputs["angle"], inputs["log_mass"]))
    unit = np.degrees(ALP.ALPHA_EM*fixed[:,0]/(4*np.pi))
    chosen = np.flatnonzero((fixed[:,3]<CUT) & (abs(unit*inputs["coupling"]-.277)<.057))
    chunks = []
    with mp.get_context("fork").Pool(args.workers) as pool:
        for start in range(0,len(pairs),5000):
            upto=min(start+5000,len(pairs))
            chunks.extend(pool.map(trajectory,pairs[start:upto], chunksize=32))
            print(f"{upto} coupled trajectories complete",flush=True)
        matches = pool.map(match_h0,[pairs[i] for i in chosen],chunksize=2)
    coupled = np.array(chunks)
    uncertain=np.where((coupled[:,2]<CUT)&(coupled[:,3]>=CUT))[0]
    for i in uncertain:
        coupled[i] = trajectory(pairs[i],rtol=1e-10,max_step=.005)
    print(f"{len(uncertain)} initially uncertain brackets reintegrated",flush=True)
    np.savez_compressed(args.output, coupled=coupled, matched_indices=chosen,
                        matched_vacuum=np.asarray([m[0] for m in matches]),
                        matched=np.asarray([m[1] for m in matches]))

if __name__ == "__main__":
    main()
