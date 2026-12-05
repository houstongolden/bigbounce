"""Independent-half cross monopole variance from a centered shell kernel."""
import hashlib
import json
import sys

import numpy as np
from scipy.fft import irfftn, rfftn

from profile_noise import DESI, HERE, WAVE, tracer_moments

sys.path.insert(0, str(WAVE/'full-mask'))
from stream import assign
from transform import COUNTS, IV, SHELL


def convolve(a, b):
    return irfftn(rfftn(a)*rfftn(b), s=a.shape, axes=(0,1,2))


def variance(kernel, w, q):
    h = convolve(kernel, w)
    c = np.sum(w*h)
    kq = convolve(kernel, q)
    m = np.sum(q*h)
    terms = [np.sum(q*convolve(kernel**2, q)), -4*np.sum(q*h*kq),
             2*c*np.sum(q*kq), 2*np.sum(q*h**2), 2*m**2, -4*c*m, c*c]
    return float(sum(terms))


def oracle():
    rng = np.random.default_rng(712)
    shape = (4, 4, 4)
    q, w = (rng.uniform(.1, 1., size=shape) for _ in range(2))
    w /= w.sum()
    q /= q.sum()
    raw = rng.uniform(-1, 1, size=shape)
    x = np.stack(np.unravel_index(np.arange(q.size), shape), axis=1)
    kernel = (raw + raw[tuple((-x % 4).T)].reshape(shape))/2
    dense = kernel[tuple(((x[:, None, :] - x[None, :, :]) % 4).transpose(2,0,1))]
    h = dense @ w.ravel()
    centered = dense-h[:, None]-h[None, :]+w.ravel() @ h
    # Features lose their w-weighted mean; count residuals transform by the transpose.
    H = np.eye(w.size) - np.outer(np.ones(w.size), w.ravel())
    np.testing.assert_allclose(centered, H @ dense @ H.T, atol=2e-15, rtol=0)
    np.testing.assert_allclose(centered @ w.ravel(), 0., atol=1e-15)
    assert np.max(np.abs((H.T @ dense @ H) @ w.ravel())) > 1e-5
    direct = q.ravel() @ (centered**2) @ q.ravel()
    error = abs(direct - variance(kernel, w, q))
    assert error < 1e-13
    return float(error)


def deposit(grid, xyz, weight):
    index = np.ravel_multi_index((assign(xyz,96,0)%96).T, grid.shape)
    np.add.at(grid.ravel(), index, weight)


def matched_grids():
    meta = json.loads((DESI/'pilot/results.json').read_text())['files']['QSO_ffa_NGC_clustering.dat.fits']
    native = {key: np.zeros((96,)*3) for key in ('low','high')}
    def collect(key, indices, xyz, weights):
        deposit(native[key], xyz, weights**2)
    data = tracer_moments(meta, collect)
    reference = json.loads((HERE.parent/'occupancy.json').read_text())
    rows = json.loads((HERE.parents[1]/'input.json').read_text())['inputs']
    for row, folder in zip(rows, ['angular-response', 'radial-latitude'], strict=True):
        key = row['latitude']
        assert data[key].count == reference[key]['raw_objects']
        q = native[key]
        np.testing.assert_allclose(q.sum(), reference[key]['data_squared_sum_inferred'], rtol=1e-10)
        path = WAVE/folder/'selected.f64'
        with path.open('rb') as f:
            assert hashlib.file_digest(f,'sha256').hexdigest() == row['sha256']
        sub = np.array(np.memmap(path,dtype='<f8',mode='r').reshape(-1,4)[7::16])
        w, s = np.zeros_like(q), np.zeros_like(q)
        deposit(w, sub[:, :3], sub[:,3])
        deposit(s, sub[:, :3], sub[:,3]**2)
        for grid in (q,w,s):
            grid /= grid.sum()
            np.testing.assert_allclose(grid.sum(),1.,atol=1e-12)
        yield key, meta['sha256'], w, q, s


def shell_kernels():
    for shell, nmode in enumerate(COUNTS):
        mask = np.zeros((96,)*3)
        mask[tuple((IV[SHELL==shell]%96).T)] = 1
        assert mask.sum() == nmode
        full = np.fft.ifftn(mask)*(mask.size/nmode)
        assert np.max(np.abs(full.imag)) < 1e-12 and abs(full[0,0,0]-1) < 1e-12
        yield full.real.copy()


def run():
    error = oracle()
    result = {}
    for key, sha, w, q, s in matched_grids():
        cells = []
        for kernel in shell_kernels():
            va, vb = (variance(kernel, w, weight) for weight in (q,s))
            assert min(va,vb) > 0
            cells.append(dict(native=va, support=vb, ratio=va/vb))
        result[key] = cells
    return dict(data_sha256=sha, grid=96, nmodes=COUNTS.tolist(),
                dense_oracle_error=error, normalized_variances=result)


if __name__ == '__main__':
    result = run()
    (HERE/'cross-variance-results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    for key, rows in result['normalized_variances'].items():
        print(key, [round(v['ratio'],6) for v in rows])
