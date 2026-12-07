"""Compare fits from nested, single-prefix and full synthetic banks."""
import argparse
import json
import math
from pathlib import Path
import numpy as np

CHUNK = 128
N = 16_384
SEED = 2026121002
ARMS = ("nested", "reference-only", "challenger-only", "complete-bank")

def unbiased_variances(matrix):
    n,m = matrix.shape[1:]
    q = matrix.mean(2)
    l = matrix.mean(1)
    grand = q.mean(1)
    r = matrix - q[:,:,None] - l[:,None,:] + grand[:,None,None]
    c = np.einsum("ijk,ijk->i", r, r)/((n-1)*(m-1))
    q = np.square(q-grand[:,None]).sum(1)/(n-1)-c/m
    l = np.square(l-grand[:,None]).sum(1)/(m-1)-c/n
    return q/32+l/32+c/1024, q/48+l/24+c/1152

def make_draw(rng, family, width):
    size = (CHUNK,width)
    if family == "gaussian":
        return rng.normal(size=size)
    if family == "student-t5":
        return rng.standard_t(5,size=size)*math.sqrt(3/5)
    raise ValueError(family)

def estimate(pair):
    reference, challenger = pair
    finite = np.isfinite(reference) & np.isfinite(challenger) & (reference>0) & (challenger>0)
    result = np.full(reference.shape,np.nan)
    result[finite] = np.sqrt(challenger[finite]/reference[finite])
    return result

def replay(case, index):
    pa,pb,pc = case["baseline_proportions"]
    truth = math.sqrt(pa*2/3+pb*4/3+pc*8/9)
    assert abs(truth-case["true_ratio"]) < 1e-12
    a,b,c = (math.sqrt(p) for p in (32*pa,32*pb,1024*pc))
    rngs = [np.random.Generator(np.random.PCG64(seed))
            for seed in np.random.SeedSequence([SEED,index]).spawn(4)]
    batches = []
    for _ in range(N//CHUNK):
        z,w,u,v = [make_draw(rng,case["family"],width) for rng,width in zip(rngs,(48,32,48,32))]
        grid = a*z[:,:,None]+b*w[:,None,:]+c*u[:,:,None]*v[:,None,:]
        reference = unbiased_variances(grid[:,:32,:32])
        challenger = unbiased_variances(grid[:,:48,:24])
        full = unbiased_variances(grid)
        batches.append(np.stack([estimate(pair) for pair in ((reference[0],challenger[1]),reference,challenger,full)]))
    rates = np.concatenate(batches,axis=1)
    valid = np.isfinite(rates)
    delta = np.log(rates/truth)
    decision = []
    for cutoff in (.95,1.05):
        wrong = valid & ((rates<=cutoff)!=(truth<=cutoff))
        counts = {name: {"invalid":int((~valid[i]).sum()), "wrong":int(wrong[i].sum()),
                         "operational_failure_rate":float((wrong[i]|~valid[i]).mean())}
                  for i,name in enumerate(ARMS)}
        contrasts = {}
        for i in (1,3):
            same = valid[0] & valid[i]
            contrasts[ARMS[i]] = {"both_valid":int(same.sum()),
                                  "only_nested_wrong":int((wrong[0]&~wrong[i]&same).sum()),
                                  "only_shared_wrong":int((wrong[i]&~wrong[0]&same).sum())}
        decision.append({"cutoff":cutoff,"counts":counts,"paired_contrasts":contrasts})
    return {"case":case["case"],"family":case["family"],"true_ratio":truth,
            "mse_log_ratio":dict(zip(ARMS,np.nanmean(delta**2,axis=1).tolist())),"gates":decision}

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("cohort",type=Path)
parser.add_argument("output",type=Path)
args = parser.parse_args()
source = json.loads(args.cohort.read_text())
assert len(source["cases"])==12 and source["replicates_per_case"]==N
result = {"seed":SEED,"replicates_per_case":N,"numpy":np.__version__,
          "cases":[replay(case,i) for i,case in enumerate(source["cases"])]}
with args.output.open("x") as out:
    print(json.dumps(result,indent=2,allow_nan=False),file=out)
