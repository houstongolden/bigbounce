"""Shared catalogue selection and native first-point P0/P2 reduction."""
import resource
import time
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits

EDGES = np.arange(.002, .02001, .002)
GRID = np.linspace(0,2.1,21001)
DERIV = 2997.92458 / np.sqrt(.315*(1+GRID)**3+.685)
CHI = np.r_[0.,np.cumsum(.5*(DERIV[1:]+DERIV[:-1])*np.diff(GRID))]


def load_catalog(path, side, target=None):
    if side not in ("low","high","full"):
        raise ValueError("Unknown latitude selection")
    with fits.open(path,memmap=True) as hdus:
        capacity = target["n"] if target is not None else hdus[1].header["NAXIS2"]
    pos = np.empty((capacity,3))
    weights = np.empty(capacity)
    seen = 0
    with fits.open(path, memmap=True) as hdus:
        rows = hdus[1].data
        for i in range(0,len(rows),200000):
            chunk = rows[i:i+200000]
            sky = SkyCoord(chunk["RA"],chunk["DEC"],unit="deg")
            z = chunk["Z"]
            keep = (z>.8) & (z<2.1)
            if side != "full":
                high = abs(sky.galactic.b.degree) > 40
                keep &= high if side == "high" else ~high
            end = seen + keep.sum()
            pos[seen:end] = np.interp(z[keep],GRID,CHI)[:,None]*sky[keep].cartesian.xyz.value.T
            weights[seen:end] = chunk["WEIGHT"][keep].astype(float)*chunk["WEIGHT_FKP"][keep].astype(float)
            seen = end
    pos, weights = pos[:seen], weights[:seen]
    if not seen: raise ValueError("Empty latitude selection")
    if target is not None and seen != target["n"]: raise ValueError("Unexpected row count")
    if target is not None and "sum_weight_fkp" in target:
        assert np.isclose(weights.sum(),target["sum_weight_fkp"],rtol=1e-12)
    assert np.abs(pos).max() < 4500
    return pos, weights


def reduce_catalogs(data_path, random_path, side, targets=(None,None), diagnostic=None):
    from mpi4py import MPI
    from pypower import CatalogFFTPower
    assert MPI.COMM_WORLD.size == 1
    start = time.monotonic()
    d,dw = load_catalog(data_path,side,targets[0])
    r,rw = load_catalog(random_path,side,targets[1])
    loaded = time.monotonic()
    p = CatalogFFTPower(data_positions1=d, data_weights1=dw, randoms_positions1=r, randoms_weights1=rw,
        position_type="pos", edges=EDGES, nmesh=96, boxsize=9000, boxcenter=np.zeros(3),
        interlacing=2, resampler="tsc", ells=(0,2), los="firstpoint").poles
    power = p.power.real
    assert np.isfinite(power).all() and np.all(np.any(power!=0,axis=1)) and np.all(p.nmodes>0)
    if diagnostic is not None:
        return diagnostic(p,d,dw,r,rw)
    cpu = resource.getrusage(resource.RUSAGE_SELF)
    return dict(n_data=len(d), n_random=len(r), sum_data=float(dw.sum()), sum_random=float(rw.sum()),
        alpha=float(dw.sum()/rw.sum()),wnorm=float(p.wnorm), shotnoise=float(p.shotnoise_nonorm/p.wnorm),
        k=p.k.tolist(), nmodes=p.nmodes.tolist(), P0=power[0].tolist(), P2=power[1].tolist(),
        load_wall_seconds=loaded-start, fft_wall_seconds=time.monotonic()-loaded,
        cpu_process_seconds=cpu.ru_utime+cpu.ru_stime,peak_rss_bytes_macos=cpu.ru_maxrss)
