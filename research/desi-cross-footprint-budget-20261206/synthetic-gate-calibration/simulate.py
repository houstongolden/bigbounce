"""Compare two crossed variance estimators on known synthetic truth."""
import argparse
import json
import math
from pathlib import Path
import numpy as np
from scipy.special import betainc

N = 16_384
CHUNK = 128
SEED = 2026121001
Z95 = 1.959963984540054
LIMITS = (.95, 1.05)
REFERENCE = (32, 32)
CHALLENGER = (48, 24)

def scenarios():
    yield "gaussian", (1., 0., 0.), "qso-only"
    yield "gaussian", (0., 1., 0.), "lrg-only"
    for family in ("gaussian", "student-t5"):
        for target, pc in ((.92,.25), (.98,.25), (1.02,.25), (1.08,.25), (.98,.60)):
            pb = (target**2 - 2/3 - (2/9)*pc) / (2/3)
            yield family, (1 - pb - pc, pb, pc), f"ratio-{target:.2f}-interaction-{pc:.2f}"

def moments(cells):
    n, m = cells.shape[1:]
    row = cells.mean(axis=2)
    col = cells.mean(axis=1)
    residual = cells - row[:, :, None] - col[:, None, :] + cells.mean(axis=(1, 2))[:, None, None]
    interaction = np.square(residual).sum(axis=(1, 2)) / ((n-1)*(m-1))
    return row.var(axis=1, ddof=1) - interaction/m, col.var(axis=1, ddof=1) - interaction/n, interaction

def variance(terms, sizes):
    n,m = sizes
    a,b,c = terms
    return a/n + b/m + c/(n*m)

def ratios(ref, alt):
    values = np.full(ref.size, np.nan)
    valid = (ref > 0) & (alt > 0) & np.isfinite(ref) & np.isfinite(alt)
    values[valid] = np.sqrt(alt[valid]/ref[valid])
    return values

def draw(rng, family, size):
    if family == "gaussian":
        return rng.standard_normal(size)
    return math.sqrt(3/5)*rng.standard_t(5, size=size)

def wilson(count, total):
    p = count/total
    d = 1 + Z95**2/total
    c = (p+Z95**2/(2*total))/d
    h = Z95*math.sqrt(p*(1-p)/total+Z95**2/(4*total**2))/d
    return [max(0., c-h), min(1., c+h)]

def summarize(values, truth, threshold):
    valid = np.isfinite(values)
    wrong = valid & ((values <= threshold) != (truth <= threshold))
    errors = int(wrong.sum())
    total = int(valid.sum())
    return wrong, {"wrong": errors, "valid": total, "invalid": int((~valid).sum()),
                   "wrong_rate": errors/total, "wrong_rate_wilson95": wilson(errors, total),
                   "operational_failures": errors + int((~valid).sum())}

def evaluate(case_index, family, proportions, name):
    a,b,c = (p*s for p,s in zip(proportions,(32,32,1024)))
    truth = math.sqrt(variance((a,b,c), CHALLENGER))
    assert min(proportions) >= 0 and abs(sum(proportions)-1) < 1e-12
    streams = [np.random.Generator(np.random.PCG64(part))
               for part in np.random.SeedSequence([SEED,case_index]).spawn(4)]
    observations = []
    for _ in range(N//CHUNK):
        z,w,u,v = [draw(rng, family, (CHUNK, size)) for rng,size in zip(streams,(48,32,48,32))]
        bank = math.sqrt(a)*z[:,:,None] + math.sqrt(b)*w[:,None,:] + math.sqrt(c)*u[:,:,None]*v[:,None,:]
        ref, alt = bank[:,:32,:32], bank[:,:48,:24]
        shared = moments(bank)
        observations.append(np.stack((
            ratios(variance(moments(ref),REFERENCE),variance(moments(alt),CHALLENGER)),
            ratios(variance(shared,REFERENCE),variance(shared,CHALLENGER)),
            ref.mean(axis=(1,2)), alt.mean(axis=(1,2)),
        )))
    nested, common, measured_ref, measured_alt = np.concatenate(observations, axis=1)
    measured_variances = [float(row.var(ddof=1)) for row in (measured_ref, measured_alt)]
    np.testing.assert_allclose(measured_variances, [1,truth**2], rtol=.08, atol=0)
    errors = {}
    for label, row in (("nested", nested), ("common", common)):
        delta = np.log(row[np.isfinite(row)]/truth)
        errors[label] = {"bias_log_ratio": float(delta.mean()), "rmse_log_ratio": float(np.sqrt(np.mean(delta**2)))}
    decisions = []
    for threshold in LIMITS:
        nw, ns = summarize(nested, truth, threshold)
        cw, cs = summarize(common, truth, threshold)
        paired = np.isfinite(nested) & np.isfinite(common)
        contrast = nw[paired].astype(int)-cw[paired].astype(int)
        nested_only, common_only = int((contrast==1).sum()), int((contrast==-1).sum())
        diff = float(contrast.mean())
        half = Z95*float(contrast.std(ddof=1))/math.sqrt(contrast.size)
        decisions.append({"threshold":threshold,"nested":ns,"common":cs,"both_valid":int(paired.sum()),
                          "only_nested_wrong":nested_only,"only_common_wrong":common_only,
                          "paired_difference":diff,"paired_difference_normal95":[diff-half,diff+half] if nested_only+common_only else None})
        if name in ("qso-only","lrg-only"):
            p = (betainc(31/2,16/2,((32/48)*(31/47))/threshold**2) if name=="qso-only" else
                 betainc(23/2,8/2, threshold**2/((32/24)*(31/23))))
            assert abs(ns["wrong_rate"]-p) <= 5*math.sqrt(p*(1-p)/N)
            decisions[-1]["exact_pure_gaussian_wrong_rate"] = float(p)
    return {"case":name,"family":family,"baseline_proportions":proportions,"true_ratio":truth,
            "measured_prefix_mean_variances":measured_variances,"ratio_errors":errors,"gates":decisions}

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
args = parser.parse_args()
report = {"replicates_per_case":N, "numpy":np.__version__, "generator":"PCG64", "seed":SEED,
          "cases":[evaluate(i,*row) for i,row in enumerate(scenarios())]}
with args.output.open("x") as stream:
    print(json.dumps(report,indent=2,allow_nan=False),file=stream)
