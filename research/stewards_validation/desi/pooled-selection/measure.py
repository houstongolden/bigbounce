"""Run with the existing NumPy + Astropy environment; output JSON to stdout."""
import hashlib
import io
import json
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits

BASE = 'https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/LSS/iron/LSScats/v1.5/'


def get(url, start, size):
    end = start + size - 1
    with urlopen(Request(url, headers={'Range': f'bytes={start}-{end}'}), timeout=60) as response:
        span = response.headers['Content-Range']
        assert response.status == 206 and span.split('/')[0] == f'bytes {start}-{end}'
        data = response.read(size + 1)
        assert len(data) == size
        return data, dict(range=span, sha256=hashlib.sha256(data).hexdigest())


def sample(cap):
    url = BASE + f'QSO_{cap}_0_clustering.ran.fits'
    header, head_receipt = get(url, 0, 28800)
    stream = io.BytesIO(header)
    primary = fits.Header.fromfile(stream)
    assert primary['NAXIS'] == 0
    h = fits.Header.fromfile(stream)
    offset, stride, total = stream.tell(), h['NAXIS1'], h['NAXIS2']
    assert h['XTENSION'] == 'BINTABLE'
    def block(i):
        row = (2*i+1)*total//32 - 128
        data, receipt = get(url, offset + stride*row, 256*stride)
        sub = h.copy()
        sub['NAXIS2'] = 256
        assert sub['PCOUNT'] == 0
        table = fits.BinTableHDU.fromstring(sub.tostring().encode('ascii') + data).data
        keys = ['RA','DEC','Z','WEIGHT','WEIGHT_FKP']
        return np.column_stack([table[k] for k in keys] + [np.full(256,i)]), receipt
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows, rec = zip(*pool.map(block, range(16)))
    return np.vstack(rows), dict(url=url, header=head_receipt, blocks=rec, rows=total, stride=stride)


def measure(rows):
    ra,dec,z,w,fkp,block = rows.T
    keep = (z > .8) & (z < 2.1)
    ra,dec,z,w = ra[keep],dec[keep],z[keep],(w*fkp)[keep]
    assert np.all(w > 0)
    w /= w.sum()
    high = np.abs(SkyCoord(ra,dec,unit='deg').galactic.b.deg) > 40
    p = w[high].sum()
    contrast = (high-p)/np.sqrt(p*(1-p))
    shell = np.searchsorted(np.linspace(.8,2.1,7)[1:-1],z)
    cells = high.astype(int)*6 + shell
    designs = dict(pooled=np.column_stack([~high,high,np.eye(6)[shell,1:]]),
                   separate=np.eye(12)[cells])
    zg = np.linspace(0,2.101,21011)
    inv = 2997.92458/np.sqrt(.315*(1+zg)**3+.685)
    r = np.interp(z,zg,np.r_[0,np.cumsum((inv[1:]+inv[:-1])*np.diff(zg)/2)])
    out = dict(counts=np.bincount(cells,minlength=12).reshape(2,6).tolist(),
               high_weight_fraction=p, modes={})
    for axis, coord in [('radial',r),('x',r*np.cos(np.deg2rad(dec))*np.cos(np.deg2rad(ra)))]:
        for k in [0,.002,.005]:
            f = np.sqrt(w[:,None])*np.exp(1j*k*coord[:,None])*np.column_stack([np.ones_like(z),contrast])
            matrices = {}
            for name,x in designs.items():
                a = np.sqrt(w[:,None])*x
                g = a.T@f
                assert np.linalg.matrix_rank(a) == a.shape[1]
                matrix = f.conj().T@f - g.conj().T@np.linalg.solve(a.T@a,g)
                residual = f-a@np.linalg.lstsq(a,f,rcond=None)[0]
                np.testing.assert_allclose(matrix,residual.conj().T@residual,atol=1e-11)
                matrices[name] = matrix
            assert min(np.linalg.eigvalsh(matrices['pooled']-matrices['separate'])) > -1e-11
            if k == 0:
                assert all(np.max(abs(m)) < 1e-11 for m in matrices.values())
            out['modes'][f'{axis}_{k}'] = {n:dict(common=m[0,0].real,contrast=m[1,1].real,
                cross_real=m[0,1].real,cross_imag=m[0,1].imag) for n,m in matrices.items()}
    return out


if __name__ == '__main__':
    results = {}
    for cap in ['NGC','SGC']:
        rows, provenance = sample(cap)
        results[cap] = dict(provenance=provenance, all=measure(rows),
                            even=measure(rows[rows[:,-1]%2==0]),odd=measure(rows[rows[:,-1]%2==1]))
    print(json.dumps(results,indent=2,allow_nan=False))
