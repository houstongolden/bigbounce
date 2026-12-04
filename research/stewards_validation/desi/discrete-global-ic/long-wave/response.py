"""Exact and rank-one scalar mean subtraction on a finite weighted mask."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from geometry import FIT, positions

BOX = 9000.
INPUT = [0., 1e-6, 3e-6, 1e-5, 3e-5, 1e-4, 3e-4, 1e-3]


def measure(xyz, weights, mesh):
    cell = np.floor((xyz / BOX + .5) * mesh).astype(int)
    assert np.all((cell >= 0) & (cell < mesh))
    flat = np.ravel_multi_index(cell.T, (mesh,)*3)
    mask = np.bincount(flat, weights=weights, minlength=mesh**3).reshape((mesh,)*3)
    mask /= mask.sum()
    freq = 2*np.pi*np.fft.fftfreq(mesh, d=BOX/mesh)
    radius2 = sum(x*x for x in np.ix_(freq, freq, freq))
    shell = (radius2 >= .002**2) & (radius2 < .004**2)
    assert shell.sum() == 658

    def transform(field):
        return np.fft.fftn(field)[shell]

    window = transform(mask)
    raw0 = np.mean(abs(window)**2)
    limits = []
    rows = {q: [] for q in INPUT}
    centers = ((np.arange(mesh)+.5)/mesh-.5)*BOX
    for direction, raw_x in enumerate(np.ix_(centers, centers, centers)):
        x = raw_x - np.sum(mask*raw_x)
        first = transform(mask*x)
        second = transform(mask*x*x)
        variance = np.sum(mask*x*x)
        exact_limit = np.mean(abs(first)**2)
        rank_limit = np.mean(abs(first)**2 - (window.conj()*second).real + abs(window)**2*variance)
        limits.append((exact_limit, rank_limit))
        for q in INPUT:
            for sign in (-1,1):
                phase = np.exp((sign*1j*q)*x)
                average = np.sum(mask*phase)
                raw = transform(mask*phase)
                mean_term = window*average
                projected = np.mean(abs(raw-mean_term)**2)
                unconstrained = np.mean(abs(raw)**2)
                mean_power = np.mean(abs(mean_term)**2)
                cross = -2*np.mean((raw*mean_term.conj()).real)
                np.testing.assert_allclose(projected,unconstrained + cross + mean_power,atol=1e-15)
                if direction == 0 and sign == 1 and q in (0.,1e-4):
                    # Move the spatial origin. The input acquires a constant complex phase.
                    shifted = np.exp(1j*q*(x+1077.))
                    shifted_centered = shifted-np.sum(mask*shifted)
                    np.testing.assert_allclose(np.mean(abs(transform(mask*shifted_centered))**2),projected,atol=1e-15)
                rows[q].append((unconstrained,cross,mean_power,projected,unconstrained-mean_power))
    limits = np.mean(limits,axis=0)
    samples = []
    for q, directions in rows.items():
        raw, cross, mean, projected, rank_one = np.mean(directions,axis=0)
        samples.append(dict(q=q,raw=raw,cross=cross,mean_squared=mean,exact=projected,rank_one=rank_one))
    np.testing.assert_allclose([samples[0]['exact'],samples[0]['rank_one']],0,atol=1e-15)
    np.testing.assert_allclose(np.array([samples[1]['exact'],samples[1]['rank_one']])/INPUT[1]**2,limits,rtol=3e-5)
    return dict(mesh=mesh,mode_count=int(shell.sum()),occupied_cells=int(np.count_nonzero(mask)),
                raw_dc_input=raw0,exact_q2_coefficient=limits[0],rank_one_q2_coefficient=limits[1],samples=samples)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog",type=Path)
    args = parser.parse_args()
    ref = json.loads((FIT/"window-mock1-NGC-low.json").read_bytes())
    xyz, weights = positions(args.catalog, "low", ref)
    output=dict(protocol_commit="612e0563",random_sha256=ref["source_sha256"][args.catalog.name],
                retained_randoms=len(xyz),box_Mpch=BOX,estimates=[measure(xyz,weights,n) for n in (48,96)])
    print(json.dumps(output,indent=2,allow_nan=False))
