"""Check all disjoint sub-samples of the same development random catalogue."""
import json

import numpy as np
from scipy.linalg import eigvalsh

from profile_noise import HERE, WAVE, support_moments


def extremes(a, b):
    values = eigvalsh(a, b)
    return values[[0, -1]].tolist()


def run():
    ref = json.loads((HERE/'results.json').read_text())['cells']
    sources = json.loads((HERE.parents[1]/'input.json').read_text())['inputs']
    result = {}
    for row, folder in zip(sources, ['angular-response', 'radial-latitude'], strict=True):
        key = row['latitude']
        path = WAVE/folder/'selected.f64'
        chosen = support_moments(path, row['sha256'])
        center = chosen.mean_num/chosen.sum_w
        catalog = np.memmap(path, mode='r', dtype='<f8').reshape(-1, 4)
        counts = np.zeros(16, dtype=int)
        numerators = np.zeros((16, 12, 12))
        masses = np.zeros(16)
        for start in range(0, len(catalog), 16384):
            data = np.asarray(catalog[start:start+16384])
            phases = np.concatenate([data[:, :3]*k for k in (.001, .006)], axis=1)
            weighted = (np.column_stack([np.cos(phases), np.sin(phases)]) - center) * data[:, 3:4]
            for index in range(16):
                f = weighted[index::16]
                weights = data[index::16, 3]
                counts[index] += len(f)
                numerators[index] += f.T @ f
                masses[index] += weights @ weights
        assert counts.sum() == row['full_rows'] and counts[7] == row['selected']
        total = numerators.sum(axis=0)
        b = numerators/masses[:, None, None]
        np.testing.assert_allclose(b[7], ref[key]['support_matrix'], atol=2e-13, rtol=0)
        native = ref[key]['native_matrix']
        result[key] = dict(native_to_full=extremes(native, total/masses.sum()),
                           native_to_offset=[extremes(native, mat) for mat in b],
                           offset_to_other_15=[extremes(mat, (total-numerators[j])/(masses.sum()-masses[j]))
                                               for j, mat in enumerate(b)], counts=counts.tolist())
    return result


if __name__ == '__main__':
    out = run()
    (HERE/'support-results.json').write_text(json.dumps(out, indent=2, allow_nan=False)+'\n')
    for k, r in out.items():
        a = np.array(r['offset_to_other_15'])
        b = np.array(r['native_to_offset'])
        print(k, r['native_to_full'], 'support envelope', a.min(), a.max(), 'native maxima', b[:,1].min(), b[:,1].max())
