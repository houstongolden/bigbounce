"""Check archived counts and rerun selected draws in dimensionless cosmic time."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from run import ALP, CUT, OMEGA_M, RECOMBINATION, ROOT, START

def reference(angle, log_mass):
    freq = 10.**log_mass / ALP.H0_EV
    vacuum = 1 - OMEGA_M
    alpha = 1.5 * math.sqrt(vacuum)

    def time(x):
        return math.asinh(math.sqrt(vacuum/OMEGA_M)*math.exp(1.5*x)) / alpha

    def background(t):
        return vacuum / np.tanh(alpha*t)**2

    def equation(t, state):
        theta, velocity = state
        return velocity, -3*math.sqrt(background(t))*velocity-freq**2*math.sin(theta)

    solution = solve_ivp(equation, (time(START), time(0)), (angle, 0),
                         method="DOP853", rtol=1e-10, atol=1e-13, dense_output=True)
    assert solution.success
    theta, velocity = solution.y
    energy = (velocity**2/2 + 2*freq**2*np.sin(theta/2)**2)/3
    h2 = background(solution.t)
    end = float(energy[-1]/h2[-1])
    lower = float(np.max(energy/h2))
    upper = float(np.max(energy[:-1]/h2[1:]))
    if lower < CUT <= upper:
        thick = energy[:-1]/h2[1:] >= CUT
        left, right = solution.t[:-1][thick], solution.t[1:][thick]
        grid = np.linspace(left, right, 513).T
        u, v = solution.sol(grid.ravel()).reshape(2, *grid.shape)
        e = (v**2/2 + 2*freq**2*np.sin(u/2)**2)/3
        b = background(grid)
        lower = max(lower, float(np.max(e/b)))
        upper = max(float(np.max(e[:, :-1]/b[:, 1:])),
                    float(np.max(energy[:-1][~thick]/h2[1:][~thick], initial=0.)))
    return float(solution.sol(time(RECOMBINATION))[0]-theta[-1]), end, lower, upper

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draws", type=Path)
    parser.add_argument("summary", type=Path)
    args = parser.parse_args()
    original = json.loads((ROOT/"reproducibility/cosmology/alp_spectator_conditioned_prior_predictive_result.json").read_text())
    summary = json.loads(args.summary.read_text())
    assert summary["draws"] == 100000
    old = original["results"]
    for arm, key in (("fixed_C8", "fixed_C_agamma_8"), ("broad_sampled_C", "broad_C_agamma_uniform_4_60")):
        unrestricted = summary["results"]["all"][arm]
        controlled = summary["results"]["today"][arm]
        assert unrestricted["historical_hits"] == old[key]["n_within_1sigma_unrestricted"]
        assert controlled["historical_hits"] == old[key]["n_joint_within_1sigma_and_spectator"]
        assert controlled["denominator"] == old[key]["n_spectator_omega_a_lt_0p01"]
    with np.load(args.draws) as data:
        t = data["trajectory"]
        assert len(t)==summary["draws"]
        distance = np.minimum(abs(t[:,2]-CUT),abs(t[:,3]-CUT))
        close = np.where(distance < 1e-7)[0]
        random = np.random.default_rng(26).choice(len(t),64,replace=False)
        indices = np.unique(np.concatenate((np.argsort(distance)[:32], random, close)))
        error = [0.,0.]
        decisions = 0
        inconclusive = 0
        for i in indices:
            delta, present, lower, upper = reference(data["angle"][i],data["log_mass"][i])
            error[0] = max(error[0],abs(delta-t[i,0]))
            error[1] = max(error[1],abs(present-t[i,1]))
            if lower >= CUT or upper < CUT:
                assert (lower>=CUT) == (t[i,2]>=CUT), (i, lower, upper, t[i])
                decisions += 1
            else:
                inconclusive += 1
        assert error[0] < 2e-6 and error[1] < 2e-3, error
    print(json.dumps({"historical_counts_exact": True, "cosmic_time_draws": len(indices),
                      "cosmic_time_classifications_agree": decisions,
                      "cosmic_time_brackets_inconclusive": inconclusive,
                      "max_abs_delta_angle_rad":error[0],"max_abs_present_fraction":error[1]}))
