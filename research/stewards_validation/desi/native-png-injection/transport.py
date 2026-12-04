"""Separate radial transport from two fixed-footprint velocity-weight controls."""
import argparse
import json
from pathlib import Path
import time

import numpy as np
from pypower import CatalogFFTPower
from scipy.ndimage import map_coordinates

from recover import AMPLITUDE, BOX, N, EDGES, KMAX, BPHI, SEEDS, load, model
from check_radial import HERE, read, project, report


def run(path, derivative_only=False):
    start = time.monotonic()
    assert path.name == "QSO_ffa_SGC_0_clustering.ran.fits"
    d,dw,r,rw,digest = load(path)
    radius = np.linalg.norm(d,axis=1)
    n = d/radius[:,None]
    coord = ((d/BOX+.5)*N).T
    axis = 2*np.pi*np.fft.fftfreq(N,d=BOX/N)
    q = (axis[:,None,None],axis[None,:,None],axis[None,None,:N//2+1])
    k2 = sum(a*a for a in q)
    use = (k2>0)&(k2<=KMAX**2)
    k, index = np.unique(np.sqrt(k2[use]),return_inverse=True)
    pk, transfer = model.physical_transfer(k,model.Z)
    sm, sp = np.zeros_like(k2), np.zeros_like(k2)
    sm[use] = np.sqrt(pk[index]/(BOX/N)**3)
    sp[use] = sm[use]/transfer[index]
    f = model.background()[1]
    inv = np.divide(f*sm,k2,out=np.zeros_like(k2),where=k2>0)
    real, moved = read("results.json"),read("radial.json")
    template = np.asarray(moved["template_per_unit"])-np.asarray(real["template_per_unit"])
    results = []
    for seed,base,adv in zip(SEEDS,real["cases"],moved["cases"]):
        if derivative_only and seed != SEEDS[0]:
            break
        assert seed==base["seed"]==adv["seed"]
        rng = np.random.default_rng(seed)
        m = np.fft.rfftn(rng.normal(size=(N,N,N)))
        def sample(mult):
            grid = np.fft.irfftn(m*mult,s=(N,N,N),axes=(0,1,2))
            return map_coordinates(grid,coord,order=3,mode="grid-wrap")
        bias = 1+model.B*sample(sm)
        png = AMPLITUDE*BPHI*sample(sp)
        vel = np.zeros(len(d))
        gradient = np.zeros(len(d))
        for i in range(3):
            vel += n[:,i]*sample(1j*inv*q[i])
            for j in range(i,3):
                gradient += (1 if i==j else 2)*n[:,i]*n[:,j]*sample(inv*q[i]*q[j])
        # Exact direct point-sum derivative of a transported weighted Fourier mode.
        wave = 2*np.pi/BOX*np.array([3,-2,1])
        phase = np.exp(1j*(d@wave))
        angle = vel*(n@wave)
        h = .01
        weight = dw*bias
        derivative = np.sum(weight*phase*(1j*angle))
        central = np.sum(weight*phase*(1j*np.sin(h*angle)/h))
        direct_error = float(abs(central-derivative)/abs(derivative))
        assert direct_error < 1.e-6
        raw = {}
        cases = (("gradient",gradient,d),("volume",gradient-2*vel/radius,d))
        if derivative_only:
            cases = tuple((str(t),0.,d+t*vel[:,None]*n) for t in (-.05,.05))
        for name,increment,positions in cases:
            spectra = []
            for sign in (1,-1):
                w = dw*(bias+increment+sign*png)
                assert np.min(w)>0
                pole = CatalogFFTPower(data_positions1=positions,data_weights1=w,
                    randoms_positions1=r,randoms_weights1=rw,edges=EDGES,ells=(0,2),nmesh=N,
                    boxsize=BOX,boxcenter=np.zeros(3),los="firstpoint",position_type="pos",
                    interlacing=2,resampler="tsc").poles
                spectra.append(dict(power=pole.power.real.tolist(),wnorm=float(pole.wnorm),
                                    shot=float(pole.shotnoise)))
            raw[name] = spectra
        # All four definitions use identical real-space zero-case denominator.
        ref = base["norms"][0]
        response = {}
        for name,case in (("real",base),("transport",adv)):
            p = np.asarray(case["power_native"])
            response[name] = (p[1]*case["norms"][1]-p[2]*case["norms"][2])/(2*ref)
        for name, pair in raw.items():
            response[name] = (np.asarray(pair[0]["power"])*pair[0]["wnorm"]
                              -np.asarray(pair[1]["power"])*pair[1]["wnorm"])/(2*ref)
        links = {"local_gradient":("gradient","real"),"spherical_volume":("volume","gradient"),
                 "transport_remainder":("transport","volume"),"total":("transport","real")}
        if derivative_only:
            centered = (response["0.05"]-response["-0.05"])/.1
            full = response["transport"]-response["real"]
            return dict(seed=seed, raw=raw, derivative=centered.tolist(),
                        unit_displacement=full.tolist(), paired_amplitude=project(centered,template).tolist(),
                        unit_amplitude=project(full,template).tolist(),
                        relative_l2=(np.linalg.norm(centered-full,axis=1)/np.linalg.norm(full,axis=1)).tolist())
        terms = {name:response[b]-response[a] for name,(b,a) in links.items()}
        np.testing.assert_allclose(sum(terms[n] for n in list(links)[:3]),terms["total"],atol=1e-8)
        results.append(dict(seed=seed,direct_mode_relative_error=direct_error,raw=raw,
                       band={name:x.tolist() for name,x in terms.items()},
                       amplitude={name:project(x,template).tolist() for name,x in terms.items()}))
    return dict(catalog_sha256=digest,results=results,summary={name:report([case["amplitude"][name]
        for case in results]) for name in results[0]["amplitude"]},seconds=time.monotonic()-start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog",type=Path)
    parser.add_argument("--derivative-only",action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.catalog,args.derivative_only),indent=2))
