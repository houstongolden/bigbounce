"""Read small, validated byte ranges from official mock1 index-1 randoms."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen
import warnings

from astropy.io import fits
from astropy.utils.exceptions import AstropyWarning
import numpy as np

BASE = "https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/mocks/EZmock/dark/v1/mock1/"
TRACERS = ("LRG", "QSO")
CAPS = ("NGC", "SGC")
PREFIX = 131072
ROW_COUNT = 512


def prefix(url):
    request = Request(url, headers={"Range": f"bytes=0-{PREFIX-1}", "User-Agent": "BigBounce research reproducibility"})
    with urlopen(request, timeout=15) as response:
        content_range = response.headers.get("Content-Range", "")
        span = re.fullmatch(fr"bytes 0-{PREFIX-1}/(\d+)", content_range)
        if response.status != 206 or span is None:
            raise ValueError(f"Server did not return the requested range: {content_range}")
        payload = response.read(PREFIX + 1)
    assert len(payload) == PREFIX
    return payload, int(span[1])


def samples(raw):
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=AstropyWarning, message="File may have been truncated")
        with fits.open(io.BytesIO(raw), memmap=False) as hdus:
            table = hdus[1]
            dtype = table.columns.dtype.newbyteorder(">")
            assert dtype.itemsize == table.header["NAXIS1"]
            offset = table.fileinfo()["datLoc"]
            rows = np.frombuffer(raw, dtype=dtype, count=ROW_COUNT, offset=offset)
            assert "TARGETID_DATA" in rows.dtype.names
            return rows.copy(), table.header["NAXIS2"]


def replay(root, hashes):
    result = {}
    for tracer in TRACERS:
        donors = {}
        for cap in CAPS:
            name = f"{tracer}_ffa_{cap}_clustering.dat.fits"
            path = root / name
            with path.open("rb") as stream:
                assert hashlib.file_digest(stream, "sha256").hexdigest() == hashes[name]
            with fits.open(path, memmap=True) as hdus:
                rows = hdus[1].data
                key = rows["TARGETID"]
                assert key.dtype.kind == "i" and key.dtype.itemsize == 8
                for i, z in zip(key, rows["Z"]):
                    assert int(i) not in donors
                    donors[int(i)] = float(z)
        for cap in CAPS:
            name = f"{tracer}_ffa_{cap}_1_clustering.ran.fits"
            blob, file_len = prefix(BASE + name)
            selected, rows = samples(blob)
            named = selected["TARGETID_DATA"]
            assert (np.isfinite(named).all() and (np.abs(named) < 2**53).all()
                    and (np.trunc(named) == named).all())
            matched = [donors.get(int(key)) for key in named]
            result[name] = dict(
                source_url=BASE + name, prefix_bytes=len(blob), prefix_sha256=hashlib.sha256(blob).hexdigest(),
                remote_size_bytes=file_len, header_row_count=rows, sampled_rows=ROW_COUNT,
                expected_whole_file_sha256=hashes[name], whole_file_verified=False,
                named_donor_matches=sum(value is not None for value in matched),
                exact_redshift_matches=sum(value == float(z) for value, z in zip(matched, selected["Z"])),
            )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = [line.split(maxsplit=1) for line in args.manifest.read_text().splitlines() if line.strip()]
    hashes = {name.removeprefix("*").removeprefix("./"): sha for sha, name in rows}
    args.output.write_text(json.dumps(replay(args.root, hashes), indent=2, allow_nan=False) + "\n")
