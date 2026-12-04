"""Verify observed DESI DR1 QSO split counts against the archived spectral inputs."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen
from shutil import copyfileobj

from analyze import analyze

BASE = "https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/LSS/iron/LSScats/v1.5/"
SIZES = {"NGC": 83298240, "SGC": 45178560}
HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archived_outputs", type=Path)
    args = parser.parse_args()
    records = {}
    for line in (HERE / "observed.sha256").read_text().splitlines():
        digest, filename = line.split()
        path = HERE / filename
        if not path.exists():
            partial = path.with_suffix(".partial")
            with urlopen(BASE + filename, timeout=120) as source, partial.open("wb") as out:
                copyfileobj(source, out)
            with partial.open("rb") as stream:
                assert hashlib.file_digest(stream, "sha256").hexdigest() == digest
            partial.replace(path)
        cap = filename.split("_")[1]
        record = analyze(path, digest, BASE, SIZES[cap])
        comparisons = {}
        for side in ("low", "high"):
            archived_file = args.archived_outputs / f"pk_split_{cap}_GALLAT_{side}.json"
            archived_bytes = archived_file.read_bytes()
            archived = json.loads(archived_bytes)["n_data"]
            broad = record["splits"]["3.1"][side]["n"]
            narrow = record["splits"]["2.1"][side]["n"]
            comparisons[side] = dict(archive=archived_file.name,
                                     archive_sha256=hashlib.sha256(archived_bytes).hexdigest(),
                                     archived_count=archived, broad_minus_archived=broad-archived,
                                     removed=broad-narrow, fraction_removed=(broad-narrow)/broad)
        records[cap] = dict(**record, comparisons=comparisons)
    assert set(records) == set(SIZES)
    (HERE / "observed-results.json").write_text(json.dumps(records, indent=2)+"\n")


if __name__ == "__main__":
    main()
