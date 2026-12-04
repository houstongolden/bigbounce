"""Reproduce the finite Cartesian mask Monte Carlo and independent Fourier mode sum."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits

N, BOX, SEED, DRAWS = 32, 9000., 846107, 512
DIGEST = "f62122ab87425e3b2e73523410710e5818ea6515d47afebbfe143898838c8969"


def random_mask(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != DIGEST:
            raise ValueError("unexpected mock1 NGC random catalog")
    mask = np.zeros((N, N, N))
    count = 0
    grid = np.linspace(0, 2.1, 21001)
    dr = 2997.92458 / np.sqrt(.315*(1+grid)**3+.685)
    chi = np.r_[0, np.cumsum(.5*(dr[1:]+dr[:-1])*np.diff(grid))]
    with fits.open(path, memmap=True) as h:
        rows = h[1].data
        for start in range(0, len(rows), 200000):
            r = rows[start:start+200000]
            sky = SkyCoord(r["RA"], r["DEC"], unit="deg")
            keep = (r["Z"]>.8) & (r["Z"]<2.1) & (abs(sky.galactic.b.degree)<=40)
            pos = np.interp(r["Z"][keep], grid, chi)[:, None]*sky[keep].cartesian.xyz.value.T
            cell = np.floor((pos/BOX+.5)*N).astype(int)
            assert np.all((cell>=0) & (cell<N))
            w = r["WEIGHT"][keep].astype(float)*r["WEIGHT_FKP"][keep].astype(float)
            np.add.at(mask, tuple(cell.T), w)
            count += len(w)
    return mask/mask.sum(), count


def validate(w):
    freq = np.fft.fftfreq(N)*N
    radius = np.sqrt(sum(v*v for v in np.meshgrid(freq, freq, freq, indexing="ij")))
    power = (1+(radius/2)**2)**-2
    power[0,0,0] = 0
    window = np.fft.fftn(w)
    boxes = [(radius >= i-.5) & (radius < i+.5) for i in (1,2,3)]
    exact = []
    for shell in boxes:
        terms = []
        for k in np.argwhere(shell):
            # q runs over the full signed grid. Inversion symmetry gives W(-q)=conj(W(q)).
            wkq = np.roll(window.conj(), tuple(k), axis=(0,1,2))
            mean = window[tuple(k)]*window.conj()
            terms.append([np.sum(power*t)/N**3 for t in
                          (abs(wkq)**2, -2*(wkq*mean.conj()).real, abs(mean)**2)])
        exact.append(np.mean(terms, axis=0))
    rng = np.random.default_rng(SEED)
    measured = np.empty((DRAWS,len(boxes),2))
    for i in range(DRAWS):
        field = np.fft.ifftn(np.fft.fftn(rng.normal(size=w.shape))*np.sqrt(power)).real
        mean = np.sum(w*field)
        for j, data in enumerate((field,field-mean)):
            p = abs(np.fft.fftn(w*data))**2
            measured[i,:,j] = [p[shell].mean() for shell in boxes]
    report = []
    for j, (base,cross,add) in enumerate(exact):
        x,y = measured[:,j].T
        ratio = y.mean()/x.mean()
        se = np.std(y-ratio*x, ddof=1)/(np.sqrt(DRAWS)*x.mean())
        report.append(dict(shell=j+1, modes=int(boxes[j].sum()), raw=base,cross=cross,mean_variance=add,
            exact_ratio=(base+cross+add)/base, measured_ratio=ratio, paired_mc_se=se,
            omit_cross_ratio=(base+add)/base))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    w, count = random_mask(parser.parse_args().catalog)
    results = validate(w)
    print(json.dumps(dict(input_sha256=DIGEST,rows=count,occupied_cells=int((w>0).sum()),mesh=N,
        box_mpc_h=BOX,seed=SEED,draws=DRAWS,numpy=np.__version__,shells=results), indent=2))
    if any(abs(s["exact_ratio"]-s["measured_ratio"])>5*s["paired_mc_se"] for s in results):
        raise SystemExit("projection closure outside numerical tolerance")
    if abs(results[0]["omit_cross_ratio"]-results[0]["measured_ratio"])<5*results[0]["paired_mc_se"]:
        raise SystemExit("failure control failed to discriminate")
