"""Full-row matched single-rank mock1 or DR1 data power for four masks."""
from pathlib import Path
import hashlib
import json
import resource
import subprocess
import sys
import time

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits

ROOT = Path(__file__).resolve().parent
PILOT = ROOT.parent / "pilot"
if len(sys.argv) < 2 or sys.argv[1] not in ("mock1", "observed"):
    raise SystemExit("Usage: fft-full.py {mock1|observed}")
SAMPLE = sys.argv[1]
PREFIX = "QSO_ffa_" if SAMPLE == "mock1" else "QSO_"
if SAMPLE == "mock1":
    FILES = json.loads((PILOT/"results.json").read_text())["files"]
else:
    observed_modes = ROOT.parent / "observed-modes"
    observed = json.loads((observed_modes/"results.json").read_text())
    data_records = json.loads((PILOT/"observed-results.json").read_text())
    official = {name:digest for digest,name in (line.split() for line in (observed_modes/"official.sha256").read_text().splitlines())}
    FILES = {}
    for name, counts in observed["counts_low_high_by_upper_cut"].items():
        assert official[name] == observed["sha256"][name]
        sides = {side: {"n": n[0]} for side,n in zip(("low","high"),counts)}
        if ".dat." in name:
            baseline = data_records[name.split("_")[1]]["splits"]["2.1"]
            assert all(sides[side]["n"] == baseline[side]["n"] for side in sides)
            sides = baseline
        FILES[name] = {"sha256":official[name], "splits":{"2.1":sides}}


def filepath(name):
    if SAMPLE == "observed" and ".ran." in name:
        return observed_modes/name
    return PILOT/name
EDGES = np.arange(.002, .02001, .002)
GRID = np.linspace(0,2.1,21001)
DERIV = 2997.92458 / np.sqrt(.315*(1+GRID)**3+.685)
CHI = np.r_[0.,np.cumsum(.5*(DERIV[1:]+DERIV[:-1])*np.diff(GRID))]


def load(name, side):
    halves = FILES[name]["splits"]["2.1"]
    if side == "full":
        target = {"n": sum(row["n"] for row in halves.values())}
        if all("sum_weight_fkp" in row for row in halves.values()):
            target["sum_weight_fkp"] = sum(row["sum_weight_fkp"] for row in halves.values())
    else:
        target = halves[side]
    pos = np.empty((target["n"],3))
    weights = np.empty(target["n"])
    seen = 0
    with fits.open(filepath(name), memmap=True) as hdus:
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
    assert seen == target["n"]
    if "sum_weight_fkp" in target:
        assert np.isclose(weights.sum(),target["sum_weight_fkp"],rtol=1e-12)
    assert np.abs(pos).max() < 4500
    return pos, weights


def measure(cap,side,mode=None):
    from mpi4py import MPI
    from pypower import CatalogFFTPower
    assert MPI.COMM_WORLD.size == 1
    start = time.monotonic()
    d,dw = load(f"{PREFIX}{cap}_clustering.dat.fits",side)
    r,rw = load(f"{PREFIX}{cap}_0_clustering.ran.fits",side)
    loaded = time.monotonic()
    p = CatalogFFTPower(data_positions1=d, data_weights1=dw, randoms_positions1=r, randoms_weights1=rw,
        position_type="pos", edges=EDGES, nmesh=96, boxsize=9000, boxcenter=np.zeros(3),
        interlacing=2, resampler="tsc", ells=(0,2), los="firstpoint").poles
    power = p.power.real
    assert np.isfinite(power).all() and np.all(np.any(power!=0,axis=1)) and np.all(p.nmodes>0)
    if mode == "injection":
        from catalog_injection import diagnose
        return diagnose(SAMPLE, cap, side, p, d, dw, r, rw, EDGES)
    if mode == "window":
        from anisotropic_window import calculate
        return calculate(SAMPLE,cap,side,p,r,rw)
    cpu = resource.getrusage(resource.RUSAGE_SELF)
    return dict(n_data=len(d), n_random=len(r), sum_data=float(dw.sum()), sum_random=float(rw.sum()),
        alpha=float(dw.sum()/rw.sum()),wnorm=float(p.wnorm), shotnoise=float(p.shotnoise_nonorm/p.wnorm),
        k=p.k.tolist(), nmodes=p.nmodes.tolist(), P0=power[0].tolist(), P2=power[1].tolist(),
        load_wall_seconds=loaded-start, fft_wall_seconds=time.monotonic()-loaded,
        cpu_process_seconds=cpu.ru_utime+cpu.ru_stime,peak_rss_bytes_macos=cpu.ru_maxrss)


if len(sys.argv) == 5 and sys.argv[4] in ("window", "injection"):
    for name in (f"{PREFIX}{sys.argv[2]}_clustering.dat.fits",f"{PREFIX}{sys.argv[2]}_0_clustering.ran.fits"):
        with filepath(name).open("rb") as stream:
            assert hashlib.file_digest(stream,"sha256").hexdigest() == FILES[name]["sha256"]
    print(json.dumps(measure(sys.argv[2], sys.argv[3], mode=sys.argv[4])))
elif len(sys.argv) == 4:
    print(json.dumps(measure(*sys.argv[2:])))
else:
    t0 = time.monotonic()
    provenance = {}
    for name, expected in FILES.items():
        with filepath(name).open("rb") as stream:
            digest = hashlib.file_digest(stream,"sha256").hexdigest()
        assert digest == expected["sha256"]
        provenance[name] = digest
    records = {}
    for cap in ("NGC","SGC"):
        for side in ("low","high"):
            output = subprocess.check_output([sys.executable,__file__,SAMPLE,cap,side],text=True)
            records[cap+"_"+side] = json.loads(output)
            print(cap,side,records[cap+"_"+side]["fft_wall_seconds"],flush=True)
    assert all(np.allclose(row["k"],records["NGC_low"]["k"],rtol=0,atol=1e-14) for row in records.values())
    assert all(row["nmodes"] == records["NGC_low"]["nmodes"] for row in records.values())
    record = dict(sample=SAMPLE,redshift=[.8,2.1], latitude_threshold_deg=40, common_boxcenter=[0,0,0],
        boxsize=9000,nmesh=96, interlacing=2,resampler="tsc",los="firstpoint",edges=EDGES.tolist(),
        nyquist=float(np.pi*96/9000), cosmology="flat Om0=0.315; c/H0=2997.92458 h^-1 Mpc",
        normalization="pypower default mesh density product, CIC 10 Mpc/h cells, each subset",
        shotnoise="pypower default auto shotnoise (subtracted from P0)",weights="WEIGHT * WEIGHT_FKP",
        checksum_sha256=provenance,wall_seconds_including_checksums=time.monotonic()-t0,
        processes="one MPI rank per subset, sequential",splits=records)
    filename = "fft-full.json" if SAMPLE == "mock1" else "fft-observed.json"
    (ROOT/filename).write_text(json.dumps(record,indent=2)+"\n")
