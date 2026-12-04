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


def expected(rate=0.):
    matrix, kin, kout, digest = model.kernel("window-mock1-SGC-low")
    multipoles = []
    for k, coefficient in zip(kin, (model.B + rate/3, 2*rate/3, 0.)):
        pk, transfer = model.physical_transfer(k,model.Z)
        p = 2*coefficient*BPHI*pk/transfer
        p[(k<2*np.pi/BOX)|(k>KMAX)] = 0
        multipoles.append(p)
    return (np.concatenate(multipoles) @ matrix).reshape(kout.shape),digest


def run(path, radial=False, convergence=False):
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
    rate = model.background()[1] if radial else 0.
    template, window_digest = expected(rate)
    los = d/np.linalg.norm(d,axis=1)[:,None]
    mesh = 128 if convergence else N
    output = []
    diagnostics = {}
    for seed in list(SEEDS)[:1] if convergence else SEEDS:
        rng = np.random.default_rng(seed)
        def modes():
            return np.fft.rfftn(rng.normal(size=(N,N,N)))
        def sample(m, scale):
            grid = np.fft.irfftn(m*scale,s=(N,N,N),axes=(0,1,2))
            return map_coordinates(grid,coord,order=3,mode="grid-wrap")
        m = modes()
        base = 1+model.B*sample(m,sm)
        linked, unrelated = sample(m,sp),sample(modes(),sp)
        pos = d
        displacement = np.zeros(len(d))
        if radial:
            wavevectors = (axis[:,None,None],axis[None,:,None],axis[None,None,:N//2+1])
            factor = np.divide(1j*rate*sm,k*k,out=np.zeros_like(sm,dtype=complex),where=k>0)
            for j, component in enumerate(wavevectors):
                displacement += los[:,j]*sample(m,factor*component)
            if convergence:
                # Independent real-space divergence via periodic centered differences.
                # Finite-difference truncation is O(dx^2), checked on a resolved band.
                resolved = k <= .003
                truth = np.fft.irfftn(m*sm*resolved,s=(N,N,N),axes=(0,1,2))
                divergence = np.zeros_like(truth)
                for j, component in enumerate(wavevectors):
                    u = np.fft.irfftn(m*factor*component*resolved,s=(N,N,N),axes=(0,1,2))
                    divergence += (np.roll(u,-1,axis=j)-np.roll(u,1,axis=j))/(2*BOX/N)
                err = np.linalg.norm(divergence + rate*truth)/np.linalg.norm(rate*truth)
                diagnostics["continuity_finite_difference_relative_l2_k_le_003"] = float(err)
                assert err < .02
                radius = np.linalg.norm(d,axis=1)
                moved = radius + displacement
                grid = np.linspace(0,2.1,21001)
                dr = 2997.92458/np.sqrt(.315*(1+grid)**3+.685)
                chi = np.r_[0,np.cumsum(.5*(dr[1:]+dr[:-1])*np.diff(grid))]
                lo,hi = np.interp([.8,2.1],grid,chi)
                diagnostics["tracers_moved_outside_cuts"] = int(np.sum((moved<=lo)|(moved>=hi)))
            pos = d + displacement[:,None]*los
            assert np.max(np.abs(pos)) < BOX/2
        powers, norms, shots = [], [], []
        for label,a,potential in (("zero",0,linked),("plus",AMPLITUDE,linked),
                                 ("minus",-AMPLITUDE,linked),("control_plus",AMPLITUDE,unrelated),
                                 ("control_minus",-AMPLITUDE,unrelated)):
            w = dw*(base+a*BPHI*potential)
            assert w.min()>0
            poles = CatalogFFTPower(data_positions1=pos,data_weights1=w,
                randoms_positions1=r,randoms_weights1=rw,edges=EDGES,ells=(0,2),nmesh=mesh,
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
        output.append(dict(seed=seed,radial_rms=float(np.sqrt(np.mean(displacement**2))),norms=norms,shotnoise=shots,power_native=powers.tolist(),
            fixed_odd=odd.tolist(),control_odd=control.tolist(),odd_amplitude=amp(odd),
            control_amplitude=amp(control),native_odd_amplitude=amp((powers[1]-powers[2])/2),
            plus_projection=amp(fixed[1]-fixed[0]),minus_projection=amp(fixed[2]-fixed[0])))
    def stats(key):
        x = np.array([row[key] for row in output])
        return dict(mean=x.mean(axis=0).tolist(),mc_se=(x.std(axis=0,ddof=1)/np.sqrt(len(x))).tolist() if len(x)>1 else None)
    return dict(diagnostics=diagnostics, radial=radial, growth_rate=rate, estimator_mesh=mesh, catalog_sha256=digest,window_sha256=window_digest,synthetic_rows=len(dw),
        random_rows=len(rw),b=model.B,bphi=BPHI,amplitude=AMPLITUDE,k=poles.k.tolist(),
        nmodes=poles.nmodes.tolist(),template_per_unit=template.tolist(),cases=output,
        aggregate={key:stats(key) for key in ("odd_amplitude","control_amplitude",
        "native_odd_amplitude","plus_projection","minus_projection","fixed_odd","control_odd")},
        elapsed_seconds=time.monotonic()-start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog",type=Path)
    parser.add_argument("--radial",action="store_true")
    parser.add_argument("--convergence",action="store_true",help="128-cubed estimator on first seed")
    args = parser.parse_args()
    print(json.dumps(run(args.catalog,args.radial,args.convergence),indent=2))
