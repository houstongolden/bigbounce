"""Measure first-point random-pair Fourier windows for the registered mock 1 split."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
from pypower import CatalogSmoothWindow, PowerSpectrumMultipoles, PowerSpectrumSmoothWindow

HERE = Path(__file__).resolve().parent
FIT = HERE.parent / "fit-dev"
ELLS = (0, 2, 4)


def positions(path, side, record):
    with path.open("rb") as source:
        assert hashlib.file_digest(source,"sha256").hexdigest() == record["source_sha256"][path.name]
    zg = np.linspace(0, 2.1, 21001)
    inv = 2997.92458 / np.sqrt(.315*(1+zg)**3 + .685)
    chi = np.r_[0., np.cumsum(.5*(inv[1:]+inv[:-1])*np.diff(zg))]
    n = record["n_random"]
    xyz = np.empty((n,3))
    weight = np.empty(n)
    start = 0
    with fits.open(path,memmap=True) as hdus:
        table = hdus[1].data
        for index in range(0,len(table),120000):
            rows = table[index:index+120000]
            sky = SkyCoord(rows["RA"],rows["DEC"],unit="deg")
            z = rows["Z"]
            high = np.abs(sky.galactic.b.degree) > 40
            keep = (z>.8) & (z<2.1) & (high if side=="high" else ~high)
            end = start + int(keep.sum())
            xyz[start:end] = np.interp(z[keep],zg,chi)[:,None]*sky[keep].cartesian.xyz.value.T
            weight[start:end] = rows["WEIGHT"][keep].astype(float)*rows["WEIGHT_FKP"][keep].astype(float)
            start = end
    assert start == n and np.isclose(weight.sum(),record["sum_random"],rtol=1e-12)
    return xyz,weight


def pack(window):
    assert [proj.ell for proj in window.projs[:3]] == list(ELLS)
    assert all(proj.wa_order==0 for proj in window.projs[:3])
    native = window.get_power(complex=False)[:3]
    occupied = window.nmodes > 0
    assert np.all(np.isfinite(native[:,occupied]))
    return {"edges":window.edges[0].tolist(),"occupied_bin_index":np.flatnonzero(occupied).tolist(),
            "k":window.k[occupied].tolist(),"nmodes":window.nmodes[occupied].astype(int).tolist(),
            "Q":native[:,occupied].tolist()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogs",type=Path)
    parser.add_argument("saved_windows",type=Path)
    parser.add_argument("cap",choices=["NGC","SGC"])
    parser.add_argument("side",choices=["low","high"])
    parser.add_argument("--box-factor",type=int,choices=[1,2],default=1)
    args = parser.parse_args()
    name = f"window-mock1-{args.cap}-{args.side}"
    record = json.loads((FIT / (name+".json")).read_text())
    path = args.catalogs / f"QSO_ffa_{args.cap}_0_clustering.ran.fits"
    xyz,w = positions(path,args.side,record)
    reference = PowerSpectrumMultipoles.load(str(args.saved_windows/(name+"-reference.npy")))
    archived = PowerSpectrumSmoothWindow.load(str(args.saved_windows/(name+"-geometry.npy")))
    size = 9000.*args.box_factor
    def measure(edges, ells):
        return CatalogSmoothWindow(randoms_positions1=xyz, randoms_weights1=w,position_type="pos",
            power_ref=reference,boxsize=size,nmesh=96*args.box_factor,edges=edges,projs=[(ell,0) for ell in ells]).poles
    native = (archived if args.box_factor==1 else
              measure(np.linspace(0,np.pi*96/9000,48*args.box_factor+1),ELLS))
    output = measure(reference.edges[0],ELLS)
    for candidate in (native, output):
        np.testing.assert_allclose(candidate.wnorm, record["expected_window_wnorm"], rtol=1e-10)
    if args.box_factor==1:
        np.testing.assert_allclose(output.k,reference.k,rtol=1e-12)
        np.testing.assert_array_equal(output.nmodes,reference.nmodes)
    np.testing.assert_allclose(native.wnorm[0],output.wnorm,rtol=1e-11)
    zero = (w.sum()**2-w@w)/native.wnorm[0]
    assert native.nmodes[0]==1 and native.k[0]==0
    np.testing.assert_allclose(native.get_power(complex=False)[0,0],zero,rtol=2e-9)
    archive_hashes = {}
    for suffix in ("geometry","reference"):
        archive_path = args.saved_windows / (name+"-"+suffix+".npy")
        with archive_path.open("rb") as source:
            archive_hashes[archive_path.name] = hashlib.file_digest(source,"sha256").hexdigest()
    data = {"source_window_sha256":archive_hashes,"box_Mpch":size,"mesh":96*args.box_factor,"random_sha256":record["source_sha256"][path.name],
            "n_random":len(w),"pair_volume_Mpch3":float(zero),"ells":list(ELLS),
            "self_volume_Mpch3":float((w@w)/native.wnorm[0]),
            "pypower_shot_volume_by_ell":(native.shotnoise_nonorm[:3].real/native.wnorm[:3]).tolist(),
            "native":pack(native),"output":pack(output)}
    (HERE/f"{args.cap}-{args.side}-box{args.box_factor}.json").write_text(json.dumps(data,indent=2)+"\n")


if __name__=="__main__":
    main()
