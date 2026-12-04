"""Monopole-only, stratified-by-mask window matrix smoke check on one random catalog."""
import json
from pathlib import Path

from astropy.coordinates import SkyCoord
from astropy.io import fits
import numpy as np
from scipy.spatial import cKDTree
from pypower import CorrelationFunctionSmoothWindow, PowerSpectrumSmoothWindowMatrix

here = Path(__file__).resolve().parent
pilot = here.parent / "pilot"
rng = np.random.default_rng(20261204)
records = {}
kout = np.array([.003, .006, .012, .024])
for cap in ("NGC", "SGC"):
    with fits.open(pilot / f"QSO_ffa_{cap}_0_clustering.ran.fits", memmap=True) as hdus:
        rows = hdus[1].data
        indices = np.sort(rng.choice(len(rows), 20000, replace=False))
        arr = rows[indices]
        ra, dec, z, w, fkp = (arr[key].astype("f8") for key in ("RA", "DEC", "Z", "WEIGHT", "WEIGHT_FKP"))
    sky = SkyCoord(ra, dec, unit="deg")
    high = abs(sky.galactic.b.degree) > 40
    # Integral of c/H(z), flat Omega_m=0.315, in h^-1 Mpc.
    grid = np.linspace(0, 2.1, 21001)
    deriv = 2997.92458 / np.sqrt(.315*(1+grid)**3+.685)
    chi = np.interp(z, grid, np.r_[0.,np.cumsum(.5*(deriv[1:]+deriv[:-1])*np.diff(grid))])
    xyz = chi[:, None]*sky.cartesian.xyz.value.T
    for side, mask in (("low", ~high), ("high", high)):
        keep = np.flatnonzero(mask & (z > .8) & (z < 2.1))
        take = rng.choice(keep, 4000, replace=False)
        tree = cKDTree(xyz[take])
        edges = np.geomspace(75, 13000, 41)
        sep = np.sqrt(edges[:-1]*edges[1:])
        # Discard first count, which includes self-pairs. Relative normalization cancels double counting.
        pairs = tree.count_neighbors(tree, edges, weights=w[take]*fkp[take], cumulative=False)[1:]
        q = pairs / np.diff(edges**3)
        q /= q[:3].mean()
        window = CorrelationFunctionSmoothWindow(sep, [q], projs=[(0,0)])
        matrix = PowerSpectrumSmoothWindowMatrix(kout, projsin=[(0,0)], projsout=[(0,None)],
                     sep=np.geomspace(.01, 2e5, 1024), window=window)
        assert np.isfinite(matrix.value).all() and np.any(matrix.value)
        records[cap+"_"+side] = dict(random_rows=len(take), shape=matrix.value.shape,
            kout=kout.tolist(), flat_input_response=matrix.value.sum(axis=0).tolist(),
            separation=sep.tolist(), normalized_pair_window=q.tolist())
(here/"window-smoke.json").write_text(json.dumps(records, indent=2)+"\n")
