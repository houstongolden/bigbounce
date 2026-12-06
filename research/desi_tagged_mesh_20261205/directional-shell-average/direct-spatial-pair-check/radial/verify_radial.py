"""Independently reduce the saved common batches and summarize sign changes."""
import argparse
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path
from statistics import covariance, mean, stdev

from scipy.stats import t


def validate(path, earlier_path):
    record = json.loads(path.read_text())
    earlier = json.loads(earlier_path.read_text())
    batches = [[value for radius in batch for channel in radius for value in channel]
               for batch in record['sample_batch_estimates']]
    columns = list(zip(*batches, strict=True))
    size = len(batches)
    assert size == 32 and len(columns) == 108
    critical = t.ppf(1-.05/(2*72), size-1)
    assert abs(record['approx_joint_95_percent_multiplier']-critical) < 1e-12
    signs = []
    beyond = []
    anchor_scores = []
    for ii, (response, error, reference) in enumerate(zip(record['estimates'], record['standard_errors'],
                                                         record['order_17_reference'], strict=True)):
        by_channel = []
        for ci, (curve, curve_error) in enumerate(zip(response, error, strict=True)):
            row = []
            for ki, (value, se) in enumerate(zip(curve, curve_error, strict=True)):
                raw = columns[(ii*3+ci)*9+ki]
                assert abs(mean(raw)-value) < 1e-13
                assert abs(stdev(raw)/sqrt(size)-se) < 1e-13
                if ii == 2:
                    previous = earlier['estimates'][ci][ki]
                    old_error = earlier['standard_errors'][ci][ki]
                    anchor_scores.append(abs(value-previous)/sqrt(se**2+old_error**2))
                if ci == 0:
                    continue
                lo, hi = record['joint_95_percent_quadrupole_intervals'][ii][ci-1][ki]
                assert abs((value-critical*se)-lo) < 1e-13
                assert abs((value+critical*se)-hi) < 1e-13
                if not lo <= reference[ci][ki] <= hi:
                    beyond.append([ii, ci-1, ki])
                row.append(1 if lo > 0 else -1 if hi < 0 else 0)
            if ci > 0:
                by_channel.append(row)
        signs.append(by_channel)
    max_covariance_error = max(
        abs(covariance(left, right)/size-actual)
        for left, row in zip(columns, record['sample_estimate_covariance'], strict=True)
        for right, actual in zip(columns, row, strict=True))
    assert max_covariance_error < 1e-13
    flips = [[ci, ki] for ci in range(2) for ki in range(9)
             if {-1,1}.issubset(row[ci][ki] for row in signs)]
    return {'result_sha256': sha256(path.read_bytes()).hexdigest(), 'signs': signs,
            'resolved_counts': [sum(value != 0 for row in panel for value in row) for panel in signs],
            'sign_changes_across_radii': flips, 'finite_rule_outside_interval': beyond,
            'anchor_max_difference_in_combined_mc_se': max(anchor_scores),
            'covariance_max_absolute_recompute_error': max_covariance_error,
            'covariance_rank_upper_bound': size-1}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('result', type=Path)
    parser.add_argument('earlier', type=Path)
    args = parser.parse_args()
    print(json.dumps(validate(args.result, args.earlier), indent=2, allow_nan=False))
