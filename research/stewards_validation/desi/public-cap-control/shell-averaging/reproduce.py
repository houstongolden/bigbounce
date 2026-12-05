"""Rebin public DESI spectra and check the grid geometry against released mode counts."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CAPS = ("NGC", "SGC", "GCcomb")
ELLS = ("0", "2", "4")


def grid_modes(box, edges):
    fundamental = 2 * np.pi / box
    radius = int(np.ceil(edges[-1] / fundamental))
    axis = np.arange(-radius, radius + 1, dtype=float) ** 2
    radii = fundamental * np.sqrt(axis[:, None, None] + axis[None, :, None] + axis[None, None, :])
    return [radii[(radii >= lo) & (radii < hi)] for lo, hi in zip(edges[:-1], edges[1:])]


def diagnostic(modes):
    moment = np.mean(modes ** -2)
    mean_k = float(modes.mean())
    return dict(count=int(modes.size), mean_k=mean_k, effective_k=float(moment ** -.5),
                inverse_square_mean=float(moment), mean_k_fractional_bias=float(mean_k ** -2 / moment - 1))


def run(directory):
    import h5py

    release = json.loads((HERE.parent / "result.json").read_text())
    spectra = {}
    for cap in CAPS:
        item = release["inputs"][cap]
        path = directory / item["filename"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"]
        with h5py.File(path) as archive:
            spectra[cap] = {ell: {k: archive[ell][k][:] for k in ("k", "k_edges", "nmodes", "value", "norm")}
                            for ell in ELLS}
    development = [json.loads((HERE.parents[1] / "fit-dev" / name).read_text())
                   for name in ("fft-observed.json", "fft-full.json")]
    edges = np.asarray(development[0]["edges"])
    assert len(edges) == 10
    base = spectra["GCcomb"]["0"]
    pilot = np.flatnonzero((base["k_edges"][:, 0] >= edges[0]-1e-12) &
                           (base["k_edges"][:, 1] <= edges[-1]+1e-12))
    assert len(pilot) == 18 and base["nmodes"][0] == 19
    inferred = 2*np.pi*(6+12*np.sqrt(2))/(19*base["k"][0])
    box = round(inferred)
    native_edges = np.r_[base["k_edges"][pilot, 0], base["k_edges"][pilot[-1], 1]]
    native_modes = grid_modes(box, native_edges)
    for i, modes in zip(pilot, native_modes):
        assert modes.size == base["nmodes"][i]
        np.testing.assert_allclose(modes.mean(), base["k"][i], atol=1e-12, rtol=0)
    devbox = development[0]["boxsize"]
    dev_modes = grid_modes(devbox, edges)
    for sample in development:
        assert sample["boxsize"] == devbox and len(sample["splits"]) == 4
        np.testing.assert_array_equal(sample["edges"], edges)
        for split in sample["splits"].values():
            np.testing.assert_array_equal(split["nmodes"], [m.size for m in dev_modes])
            np.testing.assert_allclose(split["k"], [m.mean() for m in dev_modes], atol=1e-12, rtol=0)
    rows = []
    for j, indices in enumerate(pilot.reshape(-1, 2)):
        np.testing.assert_allclose(native_edges[2*j:2*j+3:2], edges[j:j+2], atol=1e-12, rtol=0)
        merged = np.concatenate(native_modes[2*j:2*j+2])
        public = diagnostic(merged)
        w = base["nmodes"][indices]
        public["two_center_fractional_bias"] = float(np.average(base["k"][indices]**-2, weights=w) /
                                                     public["inverse_square_mean"] - 1)
        poles = {}
        for ell in ELLS:
            powers = []
            for cap in CAPS:
                dat = spectra[cap][ell]
                np.testing.assert_array_equal(dat["nmodes"][indices], w)
                np.testing.assert_allclose(dat["k_edges"][indices], base["k_edges"][indices])
                powers.append(np.average(dat["value"][indices], weights=w))
            n,s,c = [spectra[cap][ell]["norm"][indices] for cap in CAPS]
            np.testing.assert_allclose(n+s,c)
            f = n/c
            np.testing.assert_allclose(f, f[0], atol=1e-14, rtol=0)
            diff = powers[0]*f[0] + powers[1]*(1-f[0]) - powers[2]
            assert abs(diff) < 1e-8
            flat = spectra["GCcomb"][ell]["value"][indices].mean()
            poles[ell] = dict(combined_power=float(powers[2]), cap_residual=float(diff),
                              equal_minus_mode_weighted=float(flat-powers[2]))
        rows.append(dict(edges=edges[j:j+2].tolist(), release=public,
                         development=diagnostic(dev_modes[j]), released_poles=poles))
    return dict(release_box_inferred=float(inferred), release_box_tested=box,
                development_box=devbox, development_splits_checked=8, bins=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    print(json.dumps(run(parser.parse_args().directory), indent=2, allow_nan=False))
