"""Native and support auto-shot expectations on the complete pilot shell grid."""
import json
import sys

import numpy as np

from profile_noise import DESI, HERE, WAVE, tracer_moments
sys.path.insert(0, str(WAVE/'angular-response'))
import angular


def projected(rows, window):
    xyz, weight = rows[:, :3], rows[:, 3]
    q = weight**2
    q /= q.sum()
    los = xyz/np.linalg.norm(xyz, axis=1)[:, None]
    second = los.T @ (q[:, None]*los)
    raw = np.stack([np.ones(len(angular.KV)),
                    2.5*(3*np.einsum('ki,ij,kj->k', angular.NHAT, second, angular.NHAT)-1)])
    fields = angular.Mesh(np.column_stack([xyz, q])).mask
    correction = (window*fields[0].conj() + fields*window[0].conj()
                  - window*window[0].conj()).real
    modes = raw - correction
    gridded = angular.assign(xyz, 96, 0) * (angular.BOX/96)
    errors = []
    for shell in range(9):
        members = np.flatnonzero(angular.SHELL == shell)
        i = members[len(members)//2]
        phase = np.exp(-1j*(gridded @ angular.KV[i]))
        pole = 2.5*(3*(los @ angular.NHAT[i])**2 - 1)
        u = np.stack([phase, pole*phase]) - window[:, i, None]
        direct = (u*u[0].conj()).real @ q
        errors.append(np.max(abs(direct-modes[:, i])))
    assert max(errors) < 1e-10
    return np.stack([angular.shell_mean(p) for p in modes]), float(max(errors))


def run():
    metadata = json.loads((DESI/'pilot/results.json').read_text())['files']['QSO_ffa_NGC_clustering.dat.fits']
    chunks = {'low': [], 'high': []}
    def collect(region, rows, xyz, weights):
        chunks[region].append(np.column_stack([xyz, weights]))
    native = tracer_moments(metadata, collect)
    input_rows = json.loads((HERE.parents[1]/'input.json').read_text())['inputs']
    totals = json.loads((HERE.parent/'occupancy.json').read_text())
    out = {}
    import hashlib
    for row, folder in zip(input_rows, ['angular-response', 'radial-latitude'], strict=True):
        key = row['latitude']
        path = WAVE/folder/'selected.f64'
        with path.open('rb') as f:
            assert hashlib.file_digest(f,'sha256').hexdigest() == row['sha256']
        support = np.array(np.memmap(path, dtype='<f8', mode='r').reshape(-1,4)[7::16])
        data = np.vstack(chunks.pop(key))
        assert len(data) == totals[key]['raw_objects'] and len(support) == row['selected']
        np.testing.assert_allclose(native[key].sum_sq, totals[key]['data_squared_sum_inferred'], rtol=1e-10)
        window = angular.Mesh(support).mask
        a, error_a = projected(data, window)
        b, error_b = projected(support, window)
        delta = a-b
        out[key] = dict(native=a.tolist(), support=b.tolist(), delta_raw_shot_units=delta.tolist(),
                        delta_power=(delta*totals[key]['shot_data']).tolist(),
                        monopole_fractional_difference=(delta[0]/b[0]).tolist(),
                        direct_oracle_max_abs=[error_a,error_b])
    return dict(data_sha256=metadata['sha256'], poles=[0,2], nmodes=angular.COUNTS.tolist(),
                edges=json.loads((DESI/'fit-dev/fft-full.json').read_text())['edges'], cells=out)


if __name__ == '__main__':
    r = run()
    (HERE/'bandpower-results.json').write_text(json.dumps(r, indent=2, allow_nan=False)+'\n')
    for region, v in r['cells'].items():
        print(region, 'P0 fractional max', np.max(abs(np.array(v['monopole_fractional_difference']))),
              'P2 raw shot units max', np.max(abs(np.array(v['delta_raw_shot_units'][1]))),
              'direct residuals', v['direct_oracle_max_abs'])
