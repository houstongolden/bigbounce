"""Out-of-half verification for selected generalized noise modes."""
import json

import numpy as np
from scipy.linalg import eigh

from profile_noise import DESI, HERE, WAVE, support_moments, tracer_moments


def half_ids(rows):
    z = rows.astype(np.uint64) + np.uint64(49171) + np.uint64(0x9E3779B97F4A7C15)
    z = (z ^ (z >> 30)) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> 27)) * np.uint64(0x94D049BB133111EB)
    return (z ^ (z >> 31)) & np.uint64(1)


def check():
    primary = json.loads((HERE/'results.json').read_text())
    selections = json.loads((HERE.parents[1]/'input.json').read_text())['inputs']
    centers = {}
    for row, folder in zip(selections, ['angular-response', 'radial-latitude'], strict=True):
        support = support_moments(WAVE/folder/'selected.f64', row['sha256'])
        centers[row['latitude']] = support.mean_num/support.sum_w

    numerators = {key: np.zeros((2, 12, 12)) for key in centers}
    counts = {key: np.zeros(2, dtype=int) for key in centers}
    sums = {key: np.zeros(2) for key in centers}

    def add(region, rows, xyz, w):
        tags = half_ids(rows)
        phases = np.concatenate((.001 * xyz, .006 * xyz), axis=1)
        centered = np.concatenate((np.cos(phases), np.sin(phases)), axis=1) - centers[region]
        for tag in (0, 1):
            use = tags == tag
            weighted = centered[use] * w[use, None]
            numerators[region][tag] += weighted.T @ weighted
            sums[region][tag] += w[use] @ w[use]
            counts[region][tag] += use.sum()

    metadata = json.loads((DESI/'pilot/results.json').read_text())['files']['QSO_ffa_NGC_clustering.dat.fits']
    native = tracer_moments(metadata, add)
    results = {}
    for key in centers:
        assert counts[key].sum() == native[key].count
        np.testing.assert_allclose(sums[key].sum(), native[key].sum_sq, rtol=1e-12)
        ref = primary['cells'][key]
        pooled = numerators[key].sum(axis=0) / sums[key].sum()
        np.testing.assert_allclose(pooled, ref['native_matrix'], atol=2e-13, rtol=0)
        b = np.asarray(ref['support_matrix'])
        a = numerators[key]/sums[key][:, None, None]
        folds = []
        for train in (0, 1):
            values, basis = eigh(a[train], b)
            v = basis[:, [0, -1]]
            test = np.diag(v.T @ a[1-train] @ v) / np.diag(v.T @ b @ v)
            folds.append(dict(train=train, selected=values[[0,-1]].tolist(), held_out=test.tolist()))
        results[key] = dict(counts=counts[key].tolist(), folds=folds,
                            max_abs_pooled_error=float(np.max(np.abs(pooled-ref['native_matrix']))))
    return dict(source_sha256=metadata['sha256'], cells=results)


if __name__ == '__main__':
    result = check()
    (HERE/'split-results.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(json.dumps(result['cells']))
