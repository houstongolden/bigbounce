"""One-rank, development-only QSO monopole/quadrupole smoke test on mock1."""
from pathlib import Path
import json
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
from mpi4py import MPI
from pypower import CatalogFFTPower

root = Path(__file__).resolve().parent
rng = np.random.default_rng(20261204)


def load(name, size):
    with fits.open(root.parent / "pilot" / name, memmap=True) as hdus:
        table = hdus[1].data
        rows = table[np.sort(rng.choice(len(table), 5*size, replace=False))]
    sky = SkyCoord(rows["RA"], rows["DEC"], unit="deg")
    z = rows["Z"]
    candidates = np.flatnonzero((abs(sky.galactic.b.degree) > 40) & (z > .8) & (z < 2.1))
    idx = rng.choice(candidates, size=size, replace=False)
    grid = np.linspace(0, 2.1, 21001)
    deriv = 2997.92458 / np.sqrt(.315*(1+grid)**3+.685)
    chi = np.interp(z[idx], grid, np.r_[0., np.cumsum(.5*(deriv[1:]+deriv[:-1])*np.diff(grid))])
    xyz = chi[:,None] * sky[idx].cartesian.xyz.value.T
    return xyz, rows["WEIGHT"][idx].astype(float)*rows["WEIGHT_FKP"][idx]


assert MPI.COMM_WORLD.size == 1
d, dw = load("QSO_ffa_NGC_clustering.dat.fits", 8000)
r, rw = load("QSO_ffa_NGC_0_clustering.ran.fits", 24000)
p = CatalogFFTPower(data_positions1=d, data_weights1=dw, randoms_positions1=r,
                    randoms_weights1=rw, position_type="pos", edges=np.linspace(.002,.014,7),
                    nmesh=48, boxsize=9000, interlacing=2, resampler="tsc", ells=(0,2),
                    los="firstpoint").poles
power = p.power.real
assert np.isfinite(power).all() and np.all(np.any(power != 0,axis=1)) and np.all(p.nmodes>0)
out = dict(sample="mock1 NGC high latitude development smoke", rank_count=1, n_data=len(d),
           n_random=len(r), nmesh=48, k=p.k.tolist(), nmodes=p.nmodes.tolist(),
           monopole=power[0].tolist(), quadrupole=power[1].tolist())
(root/"fft-smoke.json").write_text(json.dumps(out,indent=2)+"\n")
