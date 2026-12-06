"""Count paired band hits and integrate out the independent broad coupling."""
import argparse
import hashlib
import json
import math
import platform
from pathlib import Path

import numpy as np
import scipy
from run import ALP, CUT, GENERATOR, ROOT, prior

BANDS = {"wmap_planck": (.342, .094), "act_planck": (.277, .057)}

def paired_summary(beta, old, new):
    first = ((beta > old[0]-old[1]) & (beta < old[0]+old[1]))
    second = ((beta > new[0]-new[1]) & (beta < new[0]+new[1]))
    n = len(beta)
    old_n, new_n = int(first.sum()), int(second.sum())
    both = int((first & second).sum())
    differences = second.astype(float) - first
    return {"denominator": n, "historical_hits": old_n, "joint_hits": new_n,
            "both": both, "historical_only": old_n-both, "joint_only": new_n-both,
            "historical_fraction": old_n/n, "joint_fraction": new_n/n,
            "historical_wilson95": prior.wilson_interval(old_n, n),
            "joint_wilson95": prior.wilson_interval(new_n, n),
            "paired_change_se": float(np.std(differences, ddof=1)/math.sqrt(n))}

def marginal_c(unit_rotation, center, sigma):
    lo, hi = prior.C_RANGE
    positive = unit_rotation > 0
    result = np.zeros_like(unit_rotation)
    u = unit_rotation[positive]
    result[positive] = np.maximum(
        0, np.minimum(hi, (center+sigma)/u)-np.maximum(lo, (center-sigma)/u))/(hi-lo)
    return result

def summarize(data):
    delta, today, lower, upper = data["trajectory"].T
    assert np.isfinite(data["trajectory"]).all()
    assert np.all(lower <= upper + 1e-12) and np.all(today <= lower + 1e-12)
    today_pass = today < CUT
    history_pass = upper < CUT
    fail_history = lower >= CUT
    unresolved = ~(history_pass | fail_history)
    assert not np.any(history_pass & ~today_pass)
    old, new = BANDS.values()
    unit_rotation = np.degrees(ALP.ALPHA_EM*delta/(4*np.pi))
    old_probability = marginal_c(unit_rotation, *old)
    new_probability = marginal_c(unit_rotation, *new)
    cuts = {"all": np.ones(len(today), dtype=bool), "today": today_pass, "history": history_pass}
    rows = {}
    for label, mask in cuts.items():
        old_c, new_c = old_probability[mask], new_probability[mask]
        rows[label] = {
            "fixed_C8": paired_summary(unit_rotation[mask]*prior.FIXED_C, old, new),
            "broad_sampled_C": paired_summary(unit_rotation[mask]*data["coupling"][mask], old, new),
            "broad_C_integrated": {
                "historical_fraction": float(old_c.mean()), "joint_fraction": float(new_c.mean()),
                "paired_change_se": float(np.std(new_c-old_c, ddof=1)/math.sqrt(mask.sum())),
            },
        }
    kinetic_scale = math.degrees(prior.FIXED_C*ALP.ALPHA_EM/(4*math.pi)
                                  * math.sqrt(6)*math.log1p(ALP.Z_REC))
    kinetic = {"fixed_c": prior.FIXED_C,
               "max_rotation_deg_at_one_percent": kinetic_scale*math.sqrt(.01),
               "max_rotation_deg_at_one_per_mille": kinetic_scale*math.sqrt(.001),
               "necessary_peak_fraction_for_joint_band_lower_edge": ((new[0]-new[1])/kinetic_scale)**2}
    return {"seed": prior.SEED, "kinematic_bound": kinetic, "bands_deg": BANDS, "spectator_fraction_limit": CUT,
            "draws": len(today), "history_indeterminate": int(unresolved.sum()),
            "today_pass_history_fail": int((today_pass & fail_history).sum()),
            "counts": {key: int(mask.sum()) for key, mask in cuts.items()},
            "results": rows}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trajectories", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with np.load(args.trajectories) as data:
        result = summarize(data)
    result["software"] = {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__}
    result["generator_sha256"] = hashlib.sha256(GENERATOR.read_bytes()).hexdigest()
    result["trajectory_archive_sha256"] = hashlib.sha256(args.trajectories.read_bytes()).hexdigest()
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
