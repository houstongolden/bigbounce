"""Verify published cap combination. Usage: python reproduce.py DIRECTORY [--fetch]."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import h5py
import numpy as np

BASE = "https://data.desi.lbl.gov/public/dr1/vac/dr1/full-shape-bao-clustering/v1.0/data/spectrum/"
MANIFEST = "dr1_vac_dr1_full-shape-bao-clustering_v1.0_data_spectrum.sha256sum"
CAPS = ("NGC", "SGC", "GCcomb")
HASHES = (
    "57aaf4e10fe4acf0cdb010e17fa537dded8a027ebb1c1f8748bd379392835087",
    "587d57952416508afd73affda8114d52fe8fdf7ee72475b79f41a2db0d4c1f02",
    "6f1ba7c6419096c046de7fb10e694bb9f56c13ed05343aa2b32e5cad3ad6e5f6",
)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("directory", type=Path)
parser.add_argument("--fetch", action="store_true")
args = parser.parse_args()
args.directory.mkdir(exist_ok=True, parents=True)


def get(name):
    target = args.directory / name
    if not target.exists() and args.fetch:
        with urlopen(BASE + name, timeout=90) as response:
            data = response.read(524289)
        assert len(data) <= 524288
        target.write_bytes(data)
    return target


manifest = get(MANIFEST).read_bytes()
receipt = {"base_url": BASE, "release_checksum_file": MANIFEST,
           "checksum_file_sha256": hashlib.sha256(manifest).hexdigest(), "inputs": {}, "multipoles": {}}
spectra = []
for cap, digest in zip(CAPS, HASHES):
    name = f"spectrum-poles_QSO_{cap}_z0.8-2.1.h5"
    path = get(name)
    assert digest.encode() + b"  " + name.encode() in manifest.splitlines()
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    with h5py.File(path) as f:
        receipt["inputs"][cap] = dict(filename=name, sha256=digest, bytes=path.stat().st_size,
                                      z_eff=float(f.attrs["zeff"]))
        spectra.append({ell: {k: f[ell][k][:] for k in
                        ("k", "k_edges", "nmodes", "norm", "num_shotnoise", "value")}
                        for ell in ("0", "2", "4")})

for ell in ("0", "2", "4"):
    n, s, c = [spec[ell] for spec in spectra]
    for k in ("k", "k_edges", "nmodes"):
        for cap in (n, s):
            np.testing.assert_allclose(cap[k], c[k], rtol=1e-13, atol=1e-15)
    np.testing.assert_allclose(n["norm"] + s["norm"], c["norm"])
    np.testing.assert_allclose(n["num_shotnoise"] + s["num_shotnoise"], c["num_shotnoise"])
    weight = n["norm"] / (n["norm"] + s["norm"])
    prediction = weight * n["value"] + (1 - weight) * s["value"]
    delta = prediction - c["value"]
    np.testing.assert_allclose(prediction, c["value"], rtol=1e-10, atol=1e-8)
    wrong = (n["value"] + s["value"]) / 2 - c["value"]
    edges = c["k_edges"]
    pilot = (edges[:, 0] >= .002 - 1e-12) & (edges[:, 1] <= .020 + 1e-12)
    assert pilot.sum() == 18
    receipt["multipoles"][ell] = dict(bins=len(delta), bins_in_pilot_interval=int(pilot.sum()),
        k_edge_range=[float(edges.min()), float(edges.max())],
        north_weight_min=float(weight.min()), north_weight_max=float(weight.max()),
        max_abs_reconstruction_error=float(max(abs(delta))),
        pilot_max_abs_equal_cap_error=float(max(abs(wrong[pilot]))),
        pilot_rms_equal_cap_error=float(np.sqrt(np.mean(wrong[pilot] ** 2))),
        shot_level_by_cap={key:float(z["num_shotnoise"][0]/z["norm"][0]) for key,z in zip(CAPS,(n,s,c))})
print(json.dumps(receipt, indent=2, allow_nan=False))
