"""Verify all mesh contrasts and apply the prespecified equivalence margins."""

from hashlib import sha256
import json
from math import isclose, sqrt
from pathlib import Path
from statistics import mean, stdev
import sys

from scipy.stats import t


def correct(actual, expected):
    assert isclose(actual, expected, rel_tol=3e-12, abs_tol=4e-13), (actual, expected)


def estimate(values, recorded, index, critical):
    avg = mean(values)
    margin = critical * stdev(values) / sqrt(len(values))
    interval = [avg-margin, avg+margin]
    stored_mean = recorded['means']
    stored_interval = recorded['joint_95_intervals']
    for i in index:
        stored_mean, stored_interval = stored_mean[i], stored_interval[i]
    correct(stored_mean, avg)
    for observed, expected in zip(stored_interval, interval, strict=True):
        correct(observed, expected)
    return {'mean':avg,'interval':interval}


def verify(path, baseline, cutoff):
    run = json.loads(path.read_text())
    for key, file in (('base',baseline),('cutoff',cutoff)):
        assert run['source_sha256'][key] == sha256(file.read_bytes()).hexdigest()
    original = json.loads(cutoff.read_bytes())
    assert run['mesh_sizes'] == [96,128,256] and run['batch_count'] == 32
    assert run['coarse_replay_errors'] and max(run['coarse_replay_errors']) < 3e-13
    assert len(run['lookup_checks']) == 6
    absolute = run['absolute_batches']
    paired = run['paired_batches']
    n = run['batch_count']
    assert all(len(rows)==n for rows in absolute+paired)
    critical = float(t.isf(.05/108,n-1))
    narrow_critical = float(t.isf(.05/48,n-1))
    broad, comparison, narrow = [], [], []
    for g, geometry in enumerate(run['output_geometry']):
        for o, k in enumerate(run['output_k']):
            for j in range(n):
                correct(absolute[0][j][0][g][o],original['baseline_batches'][j][g][o])
            for k_target, target in enumerate(run['targets'][:3]):
                for m, mesh in enumerate(run['mesh_sizes']):
                    values = [batch[k_target][g][o] for batch in absolute[m]]
                    stats = estimate(values,run['mesh_broadband'],(m,k_target,g,o),critical)
                    broad.append({'mesh':mesh,'target':target,'geometry':geometry,'output_k':k,**stats})
                threshold = .05*abs(mean(batch[min(k_target,1)][g][o] for batch in absolute[0]))
                for c, (fine, coarse) in enumerate(((1,0),(2,0),(2,1))):
                    values = []
                    for p,a,b in zip(paired[c],absolute[fine],absolute[coarse],strict=True):
                        val = a[k_target][g][o]-b[k_target][g][o]
                        correct(p[k_target][g][o],val)
                        values.append(val)
                    stats = estimate(values,run['paired_broadband'],(c,k_target,g,o),critical)
                    lo,hi = stats['interval']
                    outcome = ('inside' if -threshold < lo and hi < threshold else
                               'outside' if hi < -threshold or lo > threshold else 'inconclusive')
                    comparison.append({'mesh_contrast':run['contrast_names'][c],
                                       'target':target,'geometry':geometry,'output_k':k,
                                       'relative_margin':threshold,'margin_outcome':outcome,**stats})
        for m, mesh in enumerate(run['mesh_sizes']):
            for t_index, target in enumerate(run['targets'][3:]):
                values = [batch[t_index+3][g][1] for batch in absolute[m]]
                stats = estimate(values,run['registered_narrow'],(m,t_index,g),narrow_critical)
                narrow.append({'mesh':mesh,'target':target,'geometry':geometry,
                               'output_k':run['output_k'][1],**stats})
    return {'broadband':broad,'paired':comparison,'narrow':narrow}


if __name__ == '__main__':
    print(json.dumps(verify(*map(Path,sys.argv[1:])),indent=2,allow_nan=False))
