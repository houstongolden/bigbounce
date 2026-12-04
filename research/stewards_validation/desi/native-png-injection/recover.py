"""Inject a real-space linear PNG bias into weighted synthetic tracer catalogs."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
from pypower import CatalogFFTPower
from scipy.ndimage import map_coordinates

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"fit-dev"))
import matched_response as model

BOX, N, KMAX, AMPLITUDE = 9000., 96, .024, 100.
SEEDS = range(76120,76128)
EDGES = np.arange(.002,.02001,.002)
BPHI = 2*1.686*(model.B-model.P)


def load(path):
    record = json.loads((HERE.parent/"pilot/results.json").read_text())["files"][path.name]
    with path.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest() == record["sha256"]
    grid = np.linspace(0,2.1,21001)
    dr = 2997.92458/np.sqrt(.315*(1+grid)**3+.685)
    distance = np.r_[0,np.cumsum(.5*(dr[:-1]+dr[1:])*np.diff(grid))]
    pos, wt = [], []
    with fits.open(path,memmap=True) as h:
        rows = h[1].data
        for i in range(0,len(rows),200000):
            r = rows[i:i+200000]
            sky = SkyCoord(r["RA"],r["DEC"],unit="deg")
            keep = (r["Z"]>.8)&(r["Z"]<2.1)&(abs(sky.galactic.b.degree)<=40)
            pos.append(np.interp(r["Z"][keep],grid,distance)[:,None]*sky[keep].cartesian.xyz.value.T)
            wt.append(r["WEIGHT"][keep].astype(float)*r["WEIGHT_FKP"][keep].astype(float))
    pos, wt = np.concatenate(pos), np.concatenate(wt)
    assert len(wt) == record["splits"]["2.1"]["low"]["n"]
    labels = np.random.default_rng(50892).integers(4,size=len(wt))
    return pos[labels==0],wt[labels==0],pos[labels==1],wt[labels==1],record["sha256"]


def expected():
    matrix, kin, kout, digest = model.kernel("window-mock1-SGC-low")
    k = kin[0]
    pk, transfer = model.physical_transfer(k,model.Z)
    p = 2*model.B*BPHI*pk/transfer
    p[(k<2*np.pi/BOX)|(k>KMAX)] = 0
    return (np.r_[p,np.zeros(kin[1:].size)] @ matrix).reshape(kout.shape),digest


def run(path):
    start = time.monotonic()
    assert path.name == "QSO_ffa_SGC_0_clustering.ran.fits"
    d,dw,r,rw,digest = load(path)
    coord = ((d/BOX+.5)*N).T
    axis = 2*np.pi*np.fft.fftfreq(N,d=BOX/N)
    k = np.sqrt(
        axis[:,None,None]**2+axis[None,:,None]**2+axis[None,None,:N//2+1]**2)
    valid = (k>0)&(k<=KMAX)
    unique, inv = np.unique(k[valid],return_inverse=True)
    pk, transfer = model.physical_transfer(unique,model.Z)
    sm, sp = np.zeros_like(k), np.zeros_like(k)
    sm[valid] = np.sqrt(pk[inv]/(BOX/N)**3)
    sp[valid] = sm[valid]/transfer[inv]
    template, window_digest = expected()
    output = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        def modes():
            return np.fft.rfftn(rng.normal(size=(N,N,N)))
        def sample(m, scale):
            grid = np.fft.irfftn(m*scale,s=(N,N,N),axes=(0,1,2))
            return map_coordinates(grid,coord,order=3,mode="grid-wrap")
        m = modes()
        base = 1+model.B*sample(m,sm)
        linked, unrelated = sample(m,sp),sample(modes(),sp)
        powers, norms, shots = [], [], []
        for label,a,potential in (("zero",0,linked),("plus",AMPLITUDE,linked),
                                 ("minus",-AMPLITUDE,linked),("control_plus",AMPLITUDE,unrelated),
                                 ("control_minus",-AMPLITUDE,unrelated)):
            w = dw*(base+a*BPHI*potential)
            assert w.min()>0
            poles = CatalogFFTPower(data_positions1=d,data_weights1=w,
                randoms_positions1=r,randoms_weights1=rw,edges=EDGES,ells=(0,2),nmesh=N,
                boxsize=BOX,boxcenter=np.zeros(3),los="firstpoint",position_type="pos",
                interlacing=2,resampler="tsc").poles
            powers.append(poles.power.real.copy())
            norms.append(float(poles.wnorm))
            shots.append(float(poles.shotnoise))
        powers = np.asarray(powers)
        fixed = powers*np.array(norms)[:,None,None]/norms[0]
        sl = np.s_[0,:]  # equal weight across nine monopole bins; fixed before sampling
        denom = np.sum(template[sl]**2)
        def amp(diff):
            return float(np.sum(diff[sl]*template[sl])/denom)
        odd = (fixed[1]-fixed[2])/2
        control = (fixed[3]-fixed[4])/2
        output.append(dict(seed=seed,norms=norms,shotnoise=shots,power_native=powers.tolist(),
            fixed_odd=odd.tolist(),control_odd=control.tolist(),odd_amplitude=amp(odd),
            control_amplitude=amp(control),native_odd_amplitude=amp((powers[1]-powers[2])/2),
            plus_projection=amp(fixed[1]-fixed[0]),minus_projection=amp(fixed[2]-fixed[0])))
    def stats(key):
        x = np.array([row[key] for row in output])
        return dict(mean=x.mean(axis=0).tolist(),mc_se=(x.std(axis=0,ddof=1)/np.sqrt(len(x))).tolist())
    return dict(catalog_sha256=digest,window_sha256=window_digest,synthetic_rows=len(dw),
        random_rows=len(rw),b=model.B,bphi=BPHI,amplitude=AMPLITUDE,k=poles.k.tolist(),
        nmodes=poles.nmodes.tolist(),template_per_unit=template.tolist(),cases=output,
        aggregate={key:stats(key) for key in ("odd_amplitude","control_amplitude",
        "native_odd_amplitude","plus_projection","minus_projection","fixed_odd","control_odd")},
        elapsed_seconds=time.monotonic()-start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog",type=Path)
    print(json.dumps(run(parser.parse_args().catalog),indent=2))
