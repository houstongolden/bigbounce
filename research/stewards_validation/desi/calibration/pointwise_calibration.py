"""Evaluate prespecified calibration transfer using the original nonlinear profiler."""
import csv
import json
import math
from pathlib import Path
import time

import numpy as np
from scipy.stats import binom

import nonlinear_coverage as model

HERE = Path(__file__).resolve().parent
TARGET = 0.6827
SEEDS = {"calibration": {0: 173101, 120: 173103}, "evaluation": {0: 271301, 120: 271303}}
SIZES = {"calibration": 384, "evaluation": 768}


def run():
    started = time.monotonic()
    matrix, hashes, operator_digest = model.templates()
    stats, boundaries, raw = {}, [], []
    for phase, seeds in SEEDS.items():
        for truth, seed in seeds.items():
            rng = np.random.Generator(np.random.PCG64(seed))
            delta = truth/100
            mean = model.value(matrix, [2.3,-delta/2,2.6,delta/2])
            group = []
            constrained_hits = free_hits = 0
            before = model.RETRIED_STARTS
            for trial in range(SIZES[phase]):
                sample = mean + rng.standard_normal(10)
                lr, cb, fb = model.statistic(matrix, sample, delta)
                group.append(lr)
                constrained_hits += int(cb)
                free_hits += int(fb)
                raw.append([phase,truth,seed,trial,lr,int(cb),int(fb)])
            stats[phase,truth] = np.asarray(group)
            boundaries.append(dict(phase=phase,truth=truth,constrained=constrained_hits,
                                   free=free_hits,retried_starts=model.RETRIED_STARTS-before))
    n = SIZES["calibration"]
    rank = math.ceil(TARGET*(n+1))
    # K = number of calibration values below the population quantile.
    # P(X_(lo) <= quantile <= X_(hi)) = P(lo <= K < hi).
    lo = int(binom.ppf(.025,n,TARGET))
    hi = int(binom.ppf(.975,n,TARGET))+1
    thresholds = {}
    for truth in SEEDS["calibration"]:
        ordered = np.sort(stats["calibration",truth])
        thresholds[truth] = dict(value=float(ordered[rank-1]),
                                 population_quantile_95=[float(ordered[lo-1]),float(ordered[hi-1])])
    coverage, pairs = [], []
    for truth,other in [(0,120),(120,0)]:
        lr = stats["evaluation",truth]
        decisions = {}
        for label,threshold in [("own",thresholds[truth]["value"]),("swapped",thresholds[other]["value"]),("plain",1.)]:
            decisions[label] = lr<=threshold
            k = int(decisions[label].sum())
            coverage.append(dict(truth=truth,rule=label,threshold=threshold,count=k,n=len(lr),
                                 fraction=k/len(lr),wilson95=model.wilson(k,len(lr))))
        for a,b in [("own","swapped"),("own","plain"),("swapped","plain")]:
            pairs.append(dict(truth=truth,first=a,second=b,first_only=int(sum(decisions[a]&~decisions[b])),
                              second_only=int(sum(decisions[b]&~decisions[a]))))
    with (HERE/"pointwise-calibration-trials.csv").open("w",newline="") as file:
        writer=csv.writer(file,lineterminator="\n")
        writer.writerow(["phase","truth","seed","trial","lr","constrained_boundary","free_boundary"])
        writer.writerows(raw)
    report=dict(protocol_commit="7b2ddf6cad0d42f55a60282ae97871b4f8699e4f",seeds=SEEDS,sizes=SIZES,
                target=TARGET,rank=rank,unconditional_probability=rank/(n+1),quantile_interval_ranks=[lo,hi],
                quantile_interval_probability=float(binom.cdf(hi-1,n,TARGET)-binom.cdf(lo-1,n,TARGET)),
                operator_sha256=operator_digest,window_sha256=hashes,thresholds=thresholds,coverage=coverage,
                discordances=pairs,boundaries=boundaries,total_trials=len(raw),elapsed_seconds=time.monotonic()-started)
    (HERE/"pointwise-calibration-results.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__ == "__main__":
    run()
