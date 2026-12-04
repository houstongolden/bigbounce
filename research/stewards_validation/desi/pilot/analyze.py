"""Run from this directory with Python, numpy and astropy after fetching SHA256SUMS files."""
import hashlib
import json
from pathlib import Path

import astropy
from astropy.coordinates import SkyCoord
from astropy.io import fits
import numpy as np

SOURCE = "https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/mocks/EZmock/dark/v1/mock1/"
COLUMNS = ["RA", "DEC", "Z", "WEIGHT", "WEIGHT_FKP"]
SIZES = {"NGC": (232058880, 1312214400), "SGC": (124470720, 736076160)}


def analyze(path, expected_digest, source, expected_size):
    size = path.stat().st_size
    assert size == expected_size
    with path.open("rb") as stream:
        actual_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    assert actual_hash == expected_digest, path
    with fits.open(path, memmap=True) as hdus:
        hdus.verify("exception")
        table = hdus[1]
        schema = {name: table.columns[name].format for name in COLUMNS}
        sums = {str(zmax): {side: {"n": 0, "sum_weight_fkp": 0.}
                           for side in ("low", "high")} for zmax in (2.1, 3.1)}
        for pos in range(0, len(table.data), 200000):
            rows = table.data[pos:pos+200000]
            ra, dec, z, weight, fkp = (rows[name].astype("f8") for name in COLUMNS)
            assert all(np.isfinite(a).all() for a in (ra, dec, z, weight, fkp))
            high = abs(SkyCoord(ra, dec, unit="deg", frame="icrs").galactic.b.deg) > 40
            weights = weight * fkp
            for zmax, sides in sums.items():
                redshift = (0.8 < z) & (z < float(zmax))
                for side, vals in sides.items():
                    selection = redshift & (high if side == "high" else ~high)
                    vals["n"] += int(selection.sum())
                    vals["sum_weight_fkp"] += float(weights[selection].sum())
        return dict(url=source+path.name, size_bytes=size, sha256=actual_hash,
                    schema=schema, total_rows=len(table.data), splits=sums)


if __name__ == "__main__":
    records = {}
    for line in Path("SHA256SUMS").read_text().splitlines():
        digest, filename = line.split()
        cap = filename.split("_")[2]
        size = SIZES[cap][int(".ran." in filename)]
        records[filename] = analyze(Path(filename), digest, SOURCE, size)
    assert len(records) == 4
    output = dict(astropy=astropy.__version__, numpy=np.__version__,
                  redshift="0.8 < Z < zmax", high="abs(ICRS to Galactic latitude) > 40 degrees",
                  summed_weight="WEIGHT * WEIGHT_FKP, float64", files=records)
    Path("results.json").write_text(json.dumps(output, indent=2)+"\n")
