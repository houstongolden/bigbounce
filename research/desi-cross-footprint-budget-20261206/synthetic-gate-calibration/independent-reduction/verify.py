"""Check independently reduced decisions on the twelve original synthetic cases."""
import argparse
import json
import math
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("original", type=Path)
parser.add_argument("reduced", type=Path)
args = parser.parse_args()
a, b = [json.loads(p.read_text()) for p in (args.original,args.reduced)]
assert (a["seed"],a["replicates_per_case"]) == (b["seed"],b["replicates_per_case"])
assert len(a["cases"]) == len(b["cases"]) == 12
max_rmse_difference = 0.0
for left,right in zip(a["cases"],b["cases"],strict=True):
    assert (left["case"],left["family"]) == (right["case"],right["family"])
    assert abs(left["true_ratio"]-right["true_ratio"]) < 2e-15
    for primary,recomputed in zip(left["gates"],right["gates"],strict=True):
        assert primary["threshold"] == recomputed["cutoff"]
        paired = recomputed["paired_contrasts"]["complete-bank"]
        for field in ("both_valid","only_nested_wrong"):
            assert primary[field] == paired[field]
        assert primary["only_common_wrong"] == paired["only_shared_wrong"]
        for main, control in (("nested","nested"),("common","complete-bank")):
            rates = recomputed["counts"][control]
            values = primary[main]
            assert (rates["wrong"],rates["invalid"]) == (values["wrong"],values["invalid"])
            rmse_error=abs(left["ratio_errors"][main]["rmse_log_ratio"]-math.sqrt(right["mse_log_ratio"][control]))
            assert rmse_error < 1e-13
            max_rmse_difference = max(max_rmse_difference, rmse_error)
print(json.dumps({"simulation_cases":12,"estimator_gate_decision_tables":48,
                  "paired_decision_tables":24,"exact_decision_count_agreement":True,
                  "maximum_log_ratio_rmse_difference":max_rmse_difference},indent=2))
