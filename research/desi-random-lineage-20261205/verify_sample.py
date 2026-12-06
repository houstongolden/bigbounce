"""Verify stored audit samples by keyed FITS row lookup."""
import argparse
import json
from pathlib import Path

from astropy.io import fits


def verify(root, result):
    verified = {}
    for tracer, regions in result["tracers"].items():
        chosen = {}
        for cap, region in regions.items():
            records = region["sampled_rows"]
            assert len(records) == len({entry["index"] for entry in records}) == 257
            with fits.open(root / f"{tracer}_ffa_{cap}_0_clustering.ran.fits", memmap=True) as hdul:
                table = hdul[1].data
                for entry in records:
                    row = table[entry["index"]]
                    key = float(row["TARGETID_DATA"])
                    assert key.is_integer() and abs(key) < 2**53 and int(key) == entry["named"]
                    chosen.setdefault(int(key), []).append((cap, entry, tuple(
                        float(row[name]) for name in ("Z", "WEIGHT", "WEIGHT_FKP")
                    )))

        matched = {}
        for donor_cap in regions:
            with fits.open(root / f"{tracer}_ffa_{donor_cap}_clustering.dat.fits", memmap=True) as hdul:
                table = hdul[1].data
                for row_index, key in enumerate(table["TARGETID"]):
                    if int(key) in chosen:
                        assert int(key) not in matched
                        row = table[row_index]
                        matched[int(key)] = tuple(
                            float(row[name]) for name in ("Z", "WEIGHT", "WEIGHT_FKP")
                        )

        for key, entries in chosen.items():
            for cap, expected, random_values in entries:
                donor = matched.get(key)
                assert expected["found"] == (donor is not None)
                for i, column in enumerate(("exact_z", "exact_weight", "exact_fkp")):
                    assert expected[column] == (donor is not None and random_values[i] == donor[i])
                label = f"{tracer}/{cap}"
                verified[label] = verified.get(label, 0) + 1
    assert len(verified) == 4 and list(verified.values()).count(257) == 4
    return {"method": "Python integer-key dictionary replay", "rows_checked": sum(verified.values()),
            "by_group": verified}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("result", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.root, json.loads(args.result.read_text())), indent=2))
