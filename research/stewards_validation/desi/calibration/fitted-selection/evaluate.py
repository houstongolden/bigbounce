"""Compare implementable and oracle nuisance calibration on fresh noise draws."""
import csv
import hashlib
import json
import sys
import time
from pathlib import Path

from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from nuisance.evaluate import CASES, nearest, observations
import nonlinear_coverage as fit


def run():
    start = time.monotonic()
    training_path = HERE.parent / "nuisance" / "results.json"
    training = json.loads(training_path.read_bytes())
    cutoffs = {tuple(cell["point"]): cell["pointwise"] for cell in training["calibration"]}
    model, windows, operator = fit.templates()
    if (windows, operator) != (training["window_sha256"], training["operator_sha256"]):
        raise ValueError("Window or compression operator differs from the frozen training fit")
    results = []
    n = 384
    with (HERE / "trials.csv").open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["case","trial","statistic","bias_low_fit","bias_high_fit",
                         "selected_low_cell","selected_high_cell","fitted_cutoff"])
        for index, point in enumerate(CASES):
            oracle_cell = nearest(point)
            fitted_only = oracle_only = switched = 0
            counts = {rule: 0 for rule in ["fitted", "oracle", "common", "wilks"]}
            for trial, data in enumerate(observations(model, point, 691020 + index, n)):
                constrained, free = fit.profile_fits(model, data, point[0] / 100)
                statistic = fit.profile_statistic(constrained, free)
                low, _, high = constrained.x
                cell = nearest((point[0], low, high))
                thresholds = {"fitted": cutoffs[cell], "oracle": cutoffs[oracle_cell],
                              "common": training["conservative"], "wilks": 1.0}
                accept = {rule: statistic <= cut for rule, cut in thresholds.items()}
                for rule in counts:
                    counts[rule] += int(accept[rule])
                switched += int(cell != oracle_cell)
                fitted_only += int(accept["fitted"] and not accept["oracle"])
                oracle_only += int(accept["oracle"] and not accept["fitted"])
                writer.writerow([index, trial, statistic, low, high, *cell[1:], cutoffs[cell]])
            discordant = fitted_only + oracle_only
            paired_p = binomtest(fitted_only, discordant).pvalue if discordant else 1.0
            assert counts["fitted"] - counts["oracle"] == fitted_only - oracle_only
            results.append(dict(point=point, seed=691020+index, n=n, switched=switched,
                counts=counts, marginal_wilson95={rule: fit.wilson(v,n) for rule,v in counts.items()},
                fitted_only=fitted_only, oracle_only=oracle_only, paired_p=paired_p))
    past = 0
    for i, result in enumerate(sorted(results, key=lambda r: r["paired_p"])):
        past = max(past, min(1.0, (len(results)-i)*result["paired_p"]))
        result["holm_p"] = past
    report = {"protocol_commit":"452382490a5536878c1cbc1c544b139666901813",
              "training_sha256":hashlib.sha256(training_path.read_bytes()).hexdigest(),
              "operator_sha256":operator, "window_sha256":windows, "cases":results,
              "elapsed_seconds":time.monotonic()-start,"optimizer_retries":fit.RETRIED_STARTS}
    (HERE / "results.json").write_text(json.dumps(report, indent=2)+"\n")


if __name__ == "__main__":
    run()
