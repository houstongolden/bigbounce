"""Reduce the fixed-paint allocation comparison on one sky."""
import argparse
import json
from pathlib import Path

import numpy as np

BOOTSTRAP = 4096
SEED = 2026120672


def estimate(x, rng):
    n, m, _ = x.shape
    mu = x.mean(axis=(0,1))
    row = x.mean(axis=1)
    col = x.mean(axis=0)
    residual = x-row[:,None,:]-col[None,:,:]+mu
    ms_residual = np.sum(residual**2,axis=(0,1))/((n-1)*(m-1))
    components = np.array([(row.var(axis=0,ddof=1)-ms_residual/m)/n,
                           (col.var(axis=0,ddof=1)-ms_residual/n)/m,
                           ms_residual/(n*m)])
    var = components.sum(axis=0)
    assert np.all(var > 0)
    q = rng.multinomial(n,np.full(n,1/n),size=BOOTSTRAP)/n
    l = rng.multinomial(m,np.full(m,1/m),size=BOOTSTRAP)/m
    boot = np.einsum("bi,ijs,bj->bs",q,x,l,optimize=True)
    return {"mean": mu.tolist(), "se": np.sqrt(var).tolist(), "signed_variance": components.tolist(),
            "bootstrap_se": boot.std(axis=0,ddof=1).tolist()}


def run(raw, pilot):
    x = np.asarray(raw["counts_minus_fkp_points"],dtype=float)
    assert x.shape==(56,32,9) and np.isfinite(x).all()
    np.testing.assert_allclose(raw["k_h_mpc"],pilot["k_h_mpc"],rtol=0,atol=1e-14)
    # Pilot reports contributions to the 16-by-16 mean. Recover field variances.
    pilot_var = np.asarray(pilot["mean_variance_components_signed"])[:,3,:]
    q,l,i = (pilot_var * np.array([16,16,256])[:,None])
    rng=np.random.default_rng(SEED)
    results = {}
    for name,(n,m) in raw["allocations"].items():
        item = estimate(x[:n,:m],rng)
        item["draw_counts"]=[n,m]
        item["paint_seconds"]=sum(raw["per_draw_seconds"][0][:n])+sum(raw["per_draw_seconds"][1][:m])
        predicted = q/n+l/m+i/(n*m)
        assert np.all(predicted > 0)
        item["pilot_predicted_se"]=np.sqrt(predicted).tolist()
        results[name]=item
    balanced,heavy=results["balanced"],results["qso_heavy"]
    ratios=np.asarray(heavy["se"])/balanced["se"]
    differences=np.asarray(heavy["mean"])-balanced["mean"]
    return {"k_h_mpc":raw["k_h_mpc"],"region":raw["region"],"bootstrap_seed":SEED,"bootstrap_draws":BOOTSTRAP,
            "allocations":results, "heavy_over_balanced_se":ratios.tolist(),
            "heavy_minus_balanced_mean":differences.tolist(),
            "primary_preflight_pass":bool(ratios[0]<0.90 and abs(differences[0])<10.),
            "shell_indices_where_heavy_is_worse":np.flatnonzero(ratios>1).tolist()}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("raw","pilot","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    a.output.write_text(json.dumps(run(json.loads(a.raw.read_text()),json.loads(a.pilot.read_text())),
                                   indent=2,allow_nan=False)+"\n")
