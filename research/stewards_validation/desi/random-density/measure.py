"""Compare observed DR1 random indices 0 and 1; no mock catalogs are involved."""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits


RELEASE = "https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/LSS/iron/LSScats/v1.5/"
Z_GRID = np.linspace(0, 2.101, 21011)
INV_H = 2997.92458 / np.sqrt(0.315 * (1 + Z_GRID)**3 + 0.685)
DIST = np.r_[0.0, np.cumsum((INV_H[1:] + INV_H[:-1]) * np.diff(Z_GRID) / 2)]
MODES = ("x002", "y002", "x005")


def accumulate(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"checksum mismatch for {path.name}")
    moments = np.zeros((2, len(MODES), 4), dtype=complex)
    counts = np.zeros(2, dtype=int)
    with fits.open(path, memmap=True) as hdus:
        rows = hdus[1].data
        for start in range(0, len(rows), 100000):
            part = rows[start:start + 100000]
            z = part["Z"].astype(float)
            keep = (z > 0.8) & (z < 2.1)
            ra, dec = (part[key][keep].astype(float) for key in ("RA", "DEC"))
            high = np.abs(SkyCoord(ra, dec, unit="deg").galactic.b.deg) > 40
            w = part["WEIGHT"][keep].astype(float) * part["WEIGHT_FKP"][keep].astype(float)
            radius_xy = np.interp(z[keep], Z_GRID, DIST) * np.cos(np.deg2rad(dec))
            x = radius_xy * np.cos(np.deg2rad(ra))
            y = radius_xy * np.sin(np.deg2rad(ra))
            source = np.cos(0.002 * x)
            for i, mask in enumerate((~high, high)):
                weights, cosine = w[mask], source[mask]
                counts[i] += mask.sum()
                for j, phase in enumerate((0.002*x[mask], 0.002*y[mask], 0.005*x[mask])):
                    wave = np.exp(1j * phase)
                    moments[i, j] += (weights.sum(), (weights*cosine).sum(),
                                      (weights*wave).sum(), (weights*wave*cosine).sum())
    return moments, counts


def transfer(moments):
    w, c, p, cp = moments.T
    return cp/w - c*p/w**2


def complex_record(value):
    return dict(real=float(value.real), imag=float(value.imag), magnitude=float(abs(value)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir", type=Path, help="existing DR1 v1.5 observed randoms")
    parser.add_argument("scratch_dir", type=Path, help="durable location for one transient FITS at a time")
    args = parser.parse_args()
    sums = Path(__file__).with_name("SHA256SUMS").read_text().splitlines()
    expected = dict(tuple(reversed(line.split())) for line in sums)
    out = {"release": RELEASE, "sha256": expected, "subsets": {}}
    for cap in ("NGC", "SGC"):
        by_index = []
        num = []
        for index in (0, 1):
            name = f"QSO_{cap}_{index}_clustering.ran.fits"
            path = args.catalog_dir / name
            if path.is_file():
                m, n = accumulate(path, expected[name])
            else:
                if shutil.disk_usage(args.scratch_dir).free < 2_000_000_000:
                    raise OSError("insufficient space for an individual random catalog")
                with tempfile.TemporaryDirectory(dir=args.scratch_dir) as scratch:
                    path = Path(scratch) / name
                    subprocess.run(["curl", "-fLsS", "--retry", "2", "-o", str(path), RELEASE+name], check=True)
                    m, n = accumulate(path, expected[name])
            by_index.append(m)
            num.append(n)
        for i, side in enumerate(("low", "high")):
            base, second = (m[i] for m in by_index)
            r0, r1, pooled = map(transfer, (base, second, base+second))
            out["subsets"][cap+"_"+side] = dict(counts=[int(n[i]) for n in num], modes={
                mode: {"index0": complex_record(r0[j]), "index1": complex_record(r1[j]),
                       "both": complex_record(pooled[j]), "abs_change_0_to_both": float(abs(pooled[j]-r0[j])),
                       "abs_difference_0_vs_1": float(abs(r1[j]-r0[j]))}
                for j, mode in enumerate(MODES)})
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
