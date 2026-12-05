"""Compare projected independent-count noise on the two existing mock1 masks."""
import hashlib
import io
import json
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
from scipy.linalg import eigh

HERE = Path(__file__).resolve().parent
WAVE = HERE.parents[2]
DESI = WAVE.parent
Z_GRID = np.linspace(0, 2.1, 21001)
INV_H = 2997.92458 / np.sqrt(.315 * (1 + Z_GRID)**3 + .685)
CHI = np.r_[0., np.cumsum((INV_H[1:] + INV_H[:-1]) * np.diff(Z_GRID) / 2)]
SHELL_EDGES = np.interp([1.2, 1.6], Z_GRID, CHI)


class Moments:
    def __init__(self):
        self.count = 0
        self.sum_w = 0.
        self.sum_sq = 0.
        self.mean_num = np.zeros(12)
        self.sq_num = np.zeros(12)
        self.gram = np.zeros((12, 12))
        self.shell = np.zeros(3)

    def add(self, xyz, weights, radius):
        angles = np.column_stack([xyz * k for k in (.001, .006)])
        features = np.column_stack([np.cos(angles), np.sin(angles)])
        weighted = weights[:, None] * features
        squared = weights**2
        self.count += len(weights)
        self.sum_w += weights.sum()
        self.sum_sq += squared.sum()
        self.mean_num += weighted.sum(axis=0)
        self.sq_num += squared @ features
        self.gram += weighted.T @ weighted
        self.shell += np.bincount(np.searchsorted(SHELL_EDGES, radius, side='right'),
                                  weights=squared, minlength=3)

    def projected(self, center):
        mean = self.sq_num / self.sum_sq
        return (self.gram / self.sum_sq - np.outer(mean, center)
                - np.outer(center, mean) + np.outer(center, center))


def tracer_moments(record, on_region=None):
    result = {key: Moments() for key in ('low', 'high')}
    digest = hashlib.sha256()
    req = Request(record['url'], headers={'Accept-Encoding': 'identity'})
    with urlopen(req, timeout=90) as response:
        def read(n):
            block = response.read(n)
            if len(block) != n:
                raise EOFError('Truncated FITS input')
            digest.update(block)
            return block

        prefix = io.BytesIO(read(28800))
        assert fits.Header.fromfile(prefix)['NAXIS'] == 0
        header = fits.Header.fromfile(prefix)
        assert header['NAXIS2'] == record['total_rows'] and header['PCOUNT'] == 0
        header_size = prefix.tell()
        buffered = prefix.read()
        for start in range(0, header['NAXIS2'], 8192):
            n = min(8192, header['NAXIS2'] - start)
            payload = buffered + read(n * header['NAXIS1'] - len(buffered))
            buffered = b''
            sub = header.copy()
            sub['NAXIS2'] = n
            rows = fits.BinTableHDU.fromstring(sub.tostring().encode('ascii') + payload).data
            z = rows['Z'].astype(float)
            take = (.8 < z) & (z < 2.1)
            sky = SkyCoord(rows['RA'][take].astype(float), rows['DEC'][take].astype(float), unit='deg')
            high = abs(sky.galactic.b.degree) > 40.
            radius = np.interp(z[take], Z_GRID, CHI)
            xyz = sky.cartesian.xyz.value.T * radius[:, None]
            w = rows['WEIGHT'][take].astype(float) * rows['WEIGHT_FKP'][take].astype(float)
            for region, keep in [('low', ~high), ('high', high)]:
                result[region].add(xyz[keep], w[keep], radius[keep])
                if on_region is not None:
                    on_region(region, start + np.flatnonzero(take)[keep], xyz[keep], w[keep])
        tail = response.read(2881)
        assert len(tail) < 2880 and not response.read(1)
        digest.update(tail)
        assert record["size_bytes"] == header_size + header["NAXIS1"] * header["NAXIS2"] + len(tail)
    assert digest.hexdigest() == record['sha256']
    return result


def support_moments(path, sha):
    with path.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == sha
    out = Moments()
    selected = np.memmap(path, mode='r', dtype='<f8').reshape(-1, 4)[7::16]
    for start in range(0, len(selected), 8192):
        batch = np.array(selected[start:start + 8192])
        out.add(batch[:, :3], batch[:, 3], np.linalg.norm(batch[:, :3], axis=1))
    return out


def run():
    metadata = json.loads((DESI/'pilot/results.json').read_text())['files']['QSO_ffa_NGC_clustering.dat.fits']
    tracers = tracer_moments(metadata)
    sources = json.loads((HERE.parents[1]/'input.json').read_text())['inputs']
    totals = json.loads((HERE.parent/'occupancy.json').read_text())
    report = {}
    for source, folder in zip(sources, ['angular-response', 'radial-latitude'], strict=True):
        key = source['latitude']
        support = support_moments(WAVE/folder/'selected.f64', source['sha256'])
        data = tracers[key]
        check = totals[key]
        assert data.count == check['raw_objects'] and support.count == check['raw_support']
        np.testing.assert_allclose([data.sum_w, data.sum_sq, support.sum_w],
                                   [check['data_sum'], check['data_squared_sum_inferred'],
                                    check['subset_random_sum']], rtol=1e-10)
        center = support.mean_num / support.sum_w
        a, b = data.projected(center), support.projected(center)
        eig, vectors = eigh(a, b)
        for index in [0, -1]:
            v = vectors[:, index]
            np.testing.assert_allclose((v @ a @ v) / (v @ b @ v), eig[index], rtol=1e-11)
        data_shell, support_shell = data.shell/data.sum_sq, support.shell/support.sum_sq
        np.testing.assert_allclose([data_shell.sum(), support_shell.sum()], 1., atol=1e-12)
        report[key] = dict(feature_ratios=(a.diagonal()/b.diagonal()).tolist(),
                           generalized_eigenvalues=eig.tolist(), support_condition=np.linalg.cond(b),
                           native_shell=data_shell.tolist(), support_shell=support_shell.tolist(),
                           shell_total_variation=.5*abs(data_shell-support_shell).sum(),
                           native_matrix=a.tolist(), support_matrix=b.tolist())
    return dict(data_sha256=metadata['sha256'], cells=report)


if __name__ == '__main__':
    out = run()
    (HERE/'results.json').write_text(json.dumps(out, indent=2, allow_nan=False)+'\n')
