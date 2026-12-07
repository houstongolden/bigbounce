"""Check each selected scenario row by scalar arithmetic on the resampled fits."""

import argparse
import json
import math
from pathlib import Path

import numpy as np

from plan_budget import bootstrap


def check(paths, result):
    rows = [json.loads(p.read_text()) for p in paths]
    fits = [bootstrap(np.array(row["counts_minus_fkp_points"]), i) for i,row in enumerate(rows)]
    verified = 0
    for label, table in result["scenarios"].items():
        grids = [fits[i] if label=="archived_trials_only" else (fits[i]+fits[i+2])/2 for i in range(2)]
        options = [table["best_under_baseline_budget"],table["frozen_48_24"],
                   *table["minimum_paint_budget_by_scenario_fraction"].values()]
        for row in options:
            if row is None:
                continue
            n,m = row["allocation"]
            passes = 0
            for sample in zip(*grids,strict=True):
                passed = True
                for coeffs in sample:
                    for j,(q,l,x) in enumerate(coeffs.T):
                        baseline = math.fsum((q/32,l/32,x/1024))
                        changed = math.fsum((q/n,l/m,x/(n*m)))
                        if not (baseline>0 and changed>0) or math.sqrt(changed/baseline)>(.95 if j==0 else 1.05):
                            passed = False
                            break
                    if not passed:
                        break
                passes += passed
            if row["pass_fraction"] != passes/len(grids[0]):
                raise ValueError(f"Scalar cross-check failed for {label} at {n}/{m}")
            verified += 1
    return {"selected_rows_verified":verified,"replicas_per_row":len(grids[0])}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources",type=Path,nargs=4)
    parser.add_argument("result",type=Path)
    args=parser.parse_args()
    print(json.dumps(check(args.sources,json.loads(args.result.read_text())),indent=2))
