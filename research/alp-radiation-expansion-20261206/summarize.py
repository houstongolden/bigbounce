"""Compare history-screened rotation counts on identical prior draws."""
import argparse
import csv
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import brentq
from run import ALP, CUT, N_EFF, RADIATION, T_CMB, VACUUM

def rows(data,coupling):
    delta,today,lower,upper=data[:,:4].T
    assert np.isfinite(data).all()
    assert np.all(lower<=upper+1e-12) and np.all(today<=lower+1e-12)
    beta=np.degrees(delta*ALP.ALPHA_EM*coupling/(4*np.pi))
    return beta, {"today":today<CUT,"history":upper<CUT,"uncertain":(lower<CUT)&(upper>=CUT),
                  "today_band":(today<CUT)&(abs(beta-.277)<.057),
                  "history_band":(upper<CUT)&(abs(beta-.277)<.057),
                  "history_band_c8":(upper<CUT)&(abs(beta*8/coupling-.277)<.057)}

def shift_metrics(values):
    return {"min":float(values.min()),"median":float(np.median(values)),
            "max":float(values.max()),"max_abs":float(np.max(abs(values)))}

def trans(old,new):
    return {"retained":int((old&new).sum()),"lost":int((old&~new).sum()),
            "gained":int((new&~old).sum())}

def reduce(draws,reference,replay):
    coefficient=draws["coupling"]
    no=reference["coupled"]
    with_rad=replay["radiation"]
    a,old=rows(no,coefficient)
    b,new=rows(with_rad,coefficient)
    idx=replay["targets"]
    assert np.array_equal(idx,np.flatnonzero(old["history_band"])) and len(idx)==59
    c,target=rows(replay["matched"],coefficient[idx])
    assert np.max(abs(replay["matched"][:,-1]-1))<1e-7
    with open("paired-rotations.csv","w",newline="") as stream:
        writer=csv.writer(stream,lineterminator=chr(10))
        writer.writerow(("draw_index","beta_no_radiation_deg","beta_radiation_deg",
                         "beta_radiation_matched_h0_deg","radiation_passes_history_and_band",
                         "matched_h0_passes_history_and_band"))
        writer.writerows(zip(idx,a[idx],b[idx],c,new["history_band"][idx],target["history_band"]))
    lost_indices = idx[~new["history_band"][idx]]
    lost = [{"draw_index": int(i), "no_radiation_history_bounds": no[i, 2:4].tolist(),
             "radiation_history_bounds": with_rad[i, 2:4].tolist(),
             "beta_radiation_deg": float(b[i])} for i in lost_indices]
    mass_ratios=10**draws["log_mass"][idx]/ALP.H0_EV
    # Approximate onset indicator in the radiation background without ALP stress.
    onset=[brentq(lambda z: 3*np.sqrt(.315*(1+z)**3+RADIATION*(1+z)**4+VACUUM)-q,0.,3000.)
           for q in mass_ratios if q>3.]
    return {
        "lost_original_hits":lost,
        "m_equals_three_h_indication_redshift":shift_metrics(np.array(onset)),
        "draws":len(coefficient),"cmb_temperature_kelvin": T_CMB,"massless_neutrino_neff":N_EFF,
        "radiation_density_reference":RADIATION,"vacuum_density_reference":VACUUM,
        "radiation_to_dust_at_z_1089_8":RADIATION*1090.8/.315,
        "counts":{"no_radiation":{k:int(v.sum()) for k,v in old.items()},
                  "radiation":{k:int(v.sum()) for k,v in new.items()}},
        "paired_history_cut":trans(old["history"],new["history"]),
        "paired_history_cut_and_band":trans(old["history_band"],new["history_band"]),
        "radiation_minus_no_radiation_deg_original_hits":shift_metrics(b[idx]-a[idx]),
        "radiation_matched_h0_minus_no_radiation_deg_original_hits":shift_metrics(c-a[idx]),
        "targeted_original_59_matched_h0":{k:int(v.sum()) for k,v in target.items()},
        "software":{"python":platform.python_version(),"numpy":np.__version__,"scipy":scipy.__version__},
    }

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("fixed","no_radiation","radiation","output"):
        parser.add_argument(key,type=Path)
    args=parser.parse_args()
    with np.load(args.fixed) as fixed,np.load(args.no_radiation) as reference,np.load(args.radiation) as replay:
        result=reduce(fixed,reference,replay)
    result["artifact_sha256"]={key:hashlib.sha256(getattr(args,key).read_bytes()).hexdigest()
                              for key in ("fixed","no_radiation","radiation")}
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
