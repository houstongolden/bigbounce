"""Compare uncertainty-aware conditional planning budgets from public draw banks."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import numpy as np

DRAWS = 4096
BATCH = 32
TARGETS = (.5, .8, .9, .95)


def fit(draw):
    _, n, m, _ = draw.shape
    q, l = draw.mean(axis=2), draw.mean(axis=1)
    residual = draw - q[:, :, None] - l[:, None, :] + draw.mean(axis=(1,2))[:, None, None]
    interaction = (residual**2).sum(axis=(1,2))/((n-1)*(m-1))
    return np.stack([q.var(axis=1,ddof=1)-interaction/m, l.var(axis=1,ddof=1)-interaction/n, interaction],axis=1)


def bootstrap(bank, stream):
    rng = np.random.default_rng(np.random.SeedSequence([2026120785, stream]))
    n, m, _ = bank.shape
    fits = []
    for _ in range(DRAWS//BATCH):
        q, l = rng.integers(n, size=(BATCH,n)), rng.integers(m, size=(BATCH,m))
        fits.append(fit(bank[q[:, :, None],l[:, None, :]]))
    return np.concatenate(fits)


def evaluate(fit_grid, costs):
    alloc = np.array(list(product(range(20,65), repeat=2)))
    scale = np.column_stack([1/alloc[:,0],1/alloc[:,1],1/(alloc[:,0]*alloc[:,1])])
    ref_scale = np.array([1/32,1/32,1/1024])
    baseline = np.einsum("t,dbts->dbs",ref_scale,fit_grid)
    rel_cost = (alloc @ costs.T)/(32*costs.sum(axis=1))
    maximum_cost = rel_cost.max(axis=1)
    counts = np.empty(len(alloc), dtype=int)
    for start in range(0,len(alloc),BATCH):
        stop = start+BATCH
        var = np.einsum("it,dbts->idbs",scale[start:stop],fit_grid)
        valid = np.all(np.isfinite(var) & (var>0) & (baseline>0),axis=(2,3))
        first = np.all(var[:,:,:,0] <= .95**2*baseline[:,:,0],axis=2)
        guard = np.all(var <= 1.05**2*baseline,axis=(2,3))
        counts[start:stop] = np.count_nonzero(valid & first & guard,axis=1)
    order = sorted(range(len(alloc)),key=lambda i:(maximum_cost[i],-counts[i],sum(alloc[i]),alloc[i,0]))

    def row(i):
        n, m = alloc[i]
        probability = counts[i]/DRAWS
        return {"allocation":[int(n),int(m)],"paint_time_ratio":rel_cost[i].tolist(),
                "pass_fraction":float(probability),"bootstrap_mc_se":float(np.sqrt(probability*(1-probability)/DRAWS))}

    within = [i for i in order if maximum_cost[i] <= 1.]
    stable = int(np.flatnonzero((alloc[:,0]==48)&(alloc[:,1]==24))[0])
    return {
        "best_under_baseline_budget":row(max(within,key=lambda i:counts[i])),
        "frozen_48_24":row(stable),
        "minimum_paint_budget_by_scenario_fraction":{
            str(q):next((row(i) for i in order if counts[i]/DRAWS>=q),None) for q in TARGETS
        },
    }


def run(paths):
    entries, fingerprints, digests = [], set(), {}
    for i,path in enumerate(paths):
        raw = path.read_bytes()
        data = json.loads(raw)
        expected_region = "NGC_high" if i%2==0 else "SGC_high"
        expected_shape = (39 if i<2 else 48,32,9)
        bank = np.array(data["counts_minus_fkp_points"])
        if data["region"] != expected_region or bank.shape != expected_shape or not np.isfinite(bank).all():
            raise ValueError("Unrecognized planning input")
        hashes = {x for axis in data["fingerprints"] for x in axis}
        if len(hashes)!=sum(expected_shape[:2]) or fingerprints & hashes:
            raise ValueError("Planning banks overlap")
        fingerprints |= hashes
        digests[("archived_" if i<2 else "fresh_")+expected_region] = sha256(raw).hexdigest()
        entries.append((bank,data["per_draw_seconds"],data["k_h_mpc"]))
    if any(row[2]!=entries[0][2] for row in entries):
        raise ValueError("Disagreeing Fourier shells")
    boots=[bootstrap(row[0],i) for i,row in enumerate(entries)]
    timing = lambda rows: np.array([[np.median(axis) for axis in row] for row in rows])
    archived = evaluate(np.stack(boots[:2],axis=1),timing([x[1] for x in entries[:2]]))
    pooled = evaluate(np.stack([(boots[i]+boots[i+2])/2 for i in range(2)],axis=1),
                      timing([tuple(a+b for a,b in zip(entries[i][1],entries[i+2][1],strict=True)) for i in range(2)]))
    return {"input_sha256":digests,"draws_per_scenario":DRAWS,"distinct_seed_fingerprints":len(fingerprints),
            "scenarios":{"archived_trials_only":archived,"equal_weight_pooled_banks":pooled}}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path,nargs=4)
    args=parser.parse_args()
    print(json.dumps(run(args.sources),indent=2,allow_nan=False))
