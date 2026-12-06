"""Independently reduce and validate paired cutoff estimates from the archive."""

from hashlib import sha256
import json
from math import fsum, isclose, sqrt
from pathlib import Path
from statistics import mean, stdev
import sys

from scipy.stats import t


def check(observed, expected):
    assert isclose(observed, expected, abs_tol=1e-12, rel_tol=1e-12), (observed, expected)


def statistics(values, critical):
    avg = mean(values)
    error = stdev(values) / sqrt(len(values))
    return avg, [avg - critical * error, avg + critical * error]


def verify(result, baseline):
    prior = baseline.read_bytes()
    base = json.loads(prior)
    run = json.loads(result.read_bytes())
    assert sha256(prior).hexdigest() == run['base_sha256']
    assert run['seed'] == base['seed'] and run['batch_count'] == base['batch_count'] == 32
    assert run['paired_replay_max_error'] < 1e-13
    assert run['template_sha256'] == base['template_sha256']
    assert run['tail_bands'] == [[.02,.03],[.03,.04],[.04,.06],[.06,.08]]
    relative = base['relative_kaiser_coefficients']
    assert relative == run['relative_coefficients']
    low_masses = base['input_mass_k2_pm'][:9]
    fixed_mass = fsum(low_masses)
    added = run['tail_band_mass']
    assert len(added) == 4 and min(added) > 0
    n = run['batch_count']
    low_rows = base['shared_response_batches']
    tail_rows = run['tail_response_batches']
    assert len(low_rows) == len(tail_rows) == n
    critical = float(t.isf(.05/48, n-1))
    results = []
    for i, (_, cutoff) in enumerate(run['tail_bands']):
        mass_ratio = (fixed_mass + fsum(added[:i+1])) / fixed_mass
        check(run['cutoff_to_baseline_mass'][i], mass_ratio)
        for geo, name in enumerate(run['output_geometry']):
            for out, k in enumerate(run['output_k']):
                baseline_values, paired_changes = [], []
                for n_batch, (low, tail) in enumerate(zip(low_rows, tail_rows, strict=True)):
                    initial = fsum(low[b][m][geo][out] * low_masses[b] * coeff
                                   for b in range(9) for m, coeff in enumerate(relative)) / fixed_mass
                    delta = fsum(tail[b][m][geo][out] * added[b] * coeff
                                 for b in range(i+1) for m, coeff in enumerate(relative)) / fixed_mass
                    check(run['baseline_batches'][n_batch][geo][out], initial)
                    baseline_values.append(initial)
                    paired_changes.append(delta)
                totals = [v+d for v,d in zip(baseline_values, paired_changes, strict=True)]
                estimate = {'cutoff':cutoff, 'geometry':name, 'k':k, 'baseline':mean(baseline_values)}
                for key, vals in [('paired_changes', paired_changes), ('totals_original_mass', totals),
                                  ('totals_cutoff_mass', [v / mass_ratio for v in totals])]:
                    avg, interval = statistics(vals, critical)
                    saved = run[key]
                    check(saved['means'][i][geo][out], avg)
                    for value, expected in zip(saved['joint_95_intervals'][i][geo][out], interval, strict=True):
                        check(value, expected)
                    estimate[key] = {'mean':avg, 'interval':interval}
                results.append(estimate)
    return {'rows':results, 'cutoff_to_baseline_mass':run['cutoff_to_baseline_mass'],
            'paired_replay_max_error':run['paired_replay_max_error']}


if __name__ == '__main__':
    print(json.dumps(verify(*map(Path, sys.argv[1:])), indent=2, allow_nan=False))
