"""Reduce fixed and coupled runs with paired draws and identical selection."""
import argparse
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import scipy
from run import ALP, CUT, VACUUM, baseline

def masks(trajectories, coupling):
    delta, today, lower, upper = trajectories[:, :4].T
    assert np.isfinite(trajectories).all()
    assert np.all(lower <= upper + 1e-12) and np.all(today <= lower + 1e-12)
    unit_rotation = np.degrees(delta*ALP.ALPHA_EM/(4*np.pi))
    historical = abs(unit_rotation*coupling-.342) < .094
    joint = abs(unit_rotation*coupling-.277) < .057
    fixed_joint = abs(unit_rotation*8-.277) < .057
    return {"today_cut": today < CUT, "history_cut": upper < CUT,
            "history_indeterminate": (lower < CUT) & (upper >= CUT),
            "today_joint": (today < CUT) & joint, "history_joint": (upper < CUT) & joint,
            "history_historical": (upper < CUT) & historical,
            "history_joint_fixed_c8": (upper < CUT) & fixed_joint}

def integrated_probability(delta, center, width):
    unit = np.degrees(delta*ALP.ALPHA_EM/(4*np.pi))
    positive = unit > 0
    lo, hi = baseline.prior.C_RANGE
    values = np.zeros(unit.size)
    values[positive] = np.maximum(
        0., np.minimum(hi,(center+width)/unit[positive])-np.maximum(lo,(center-width)/unit[positive]))/(hi-lo)
    return values

def distribution(values):
    return dict(zip(("min","median","max"), map(float, np.quantile(values,[0,.5,1]))))

def paired(previous, current):
    return {"retained": int((previous & current).sum()),
            "lost": int((previous & ~current).sum()),
            "gained": int((~previous & current).sum())}

def reduce(fixed, derived):
    first, coupled = fixed["trajectory"], derived["coupled"]
    c = fixed["coupling"]
    old, new = masks(first, c), masks(coupled, c)
    assert old["history_joint"].sum()==58 and old["history_indeterminate"].sum()==0
    retained = old["history_joint"] & new["history_joint"]
    indices = derived["matched_indices"]
    assert np.array_equal(indices,np.flatnonzero(old["history_joint"]))
    matched = derived["matched"]
    chosen = masks(matched,c[indices])
    assert np.max(abs(matched[:,-1]-1)) < 1e-7
    beta_shift = np.degrees(ALP.ALPHA_EM*c*(coupled[:,0]-first[:,0])/(4*np.pi))
    result = {
        "draws": len(first),
        "counts": {"fixed_background": {k:int(v.sum()) for k,v in old.items()},
                   "coupled_fixed_physical_dust_and_vacuum": {k:int(v.sum()) for k,v in new.items()}},
        "paired_full_history_cut": paired(old["history_cut"], new["history_cut"]),
        "paired_joint_band_and_full_history_cut": paired(old["history_joint"],new["history_joint"]),
        "joint_band_frequencies_integrating_broad_c": {
            "fixed_background": float(integrated_probability(first[:,0],.277,.057)[old["history_cut"]].mean()),
            "coupled": float(integrated_probability(coupled[:,0],.277,.057)[new["history_cut"]].mean()),
        },
        "original_58": {"fixed_vacuum_max_abs_beta_shift_deg": float(np.max(abs(beta_shift[old["history_joint"]]))),
                        "fixed_vacuum_relative_h0_change": distribution(coupled[old["history_joint"],-1]-1),
                        "adjusted_vacuum_to_match_h0": distribution(derived["matched_vacuum"]),
                        "fixed_h0_max_abs_beta_shift_deg": float(np.max(abs(np.degrees(
                            ALP.ALPHA_EM*c[indices]*(matched[:,0]-first[indices,0])/(4*np.pi))))),
                        "fixed_h0_still_in_joint_band_below_one_percent": int(chosen["history_joint"].sum()),
                        "fixed_h0_still_below_one_percent": int(chosen["history_cut"].sum()),
                        "fixed_h0_indeterminate": int(chosen["history_indeterminate"].sum())},
        "retained_joint_hits_h0_change": distribution(coupled[retained,-1]-1),
        "physical_vacuum_relative_to_reference_critical_density": VACUUM,
        "software": {"numpy":np.__version__,"scipy":scipy.__version__,"python":platform.python_version()},
    }
    return result

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("fixed","coupled","output"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    with np.load(args.fixed) as fixed, np.load(args.coupled) as coupled:
        result=reduce(fixed,coupled)
    result["input_sha256"] = hashlib.sha256(args.fixed.read_bytes()).hexdigest()
    result["output_trajectory_sha256"] = hashlib.sha256(args.coupled.read_bytes()).hexdigest()
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
