"""Exercise the cross-tracer intake end to end with labeled local synthetic peers."""

import argparse
import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.table import Table, vstack
import numpy as np

from paired_fits_intake import bind_lrg, run
from qso_overlap import bind_inputs

COLUMNS = ("TARGETID", "RA", "DEC", "Z", "WEIGHT", "WEIGHT_FKP")


def synthetic_peer(source_path, name):
    samples = []
    with fits.open(source_path, memmap=True) as source:
        table = source[1].data
        safe = (table["Z"] > .85) & (table["Z"] < 1.03)
        candidates = np.flatnonzero(safe)[:20_000]
        sky = SkyCoord(table["RA"][candidates], table["DEC"][candidates], unit="deg")
        latitude = np.abs(sky.galactic.b.deg)
        for selected in (candidates[latitude < 38][:3], candidates[latitude > 42][:3]):
            assert len(selected) == 3
            peer = Table({field: table[field][selected] for field in COLUMNS}, copy=True)
            peer["Z"][1] += .02
            peer["RA"][2] = (peer["RA"][2] + .001) % 360
            peer["WEIGHT"] *= 1.25
            samples.append(peer[[2, 0, 1]])
    vstack(samples).write(name)


def bound_file(path):
    with path.open("rb") as stream:
        return dict(path=path.name, sha256=hashlib.file_digest(stream, "sha256").hexdigest())


def test(directory, scratch):
    _, real_qso = bind_inputs(directory)
    with TemporaryDirectory(dir=scratch, prefix="synthetic-fixed-mock1-") as temp:
        root = Path(temp)
        manifest = {"purpose": "development", "realization": "mock1", "caps": {}}
        for cap, files in real_qso.items():
            manifest["caps"][cap] = {}
            for role, qso in files.items():
                os.link(qso, root / qso.name)
                peer = root / qso.name.replace("QSO_", "LRG_", 1)
                synthetic_peer(qso, peer)
                manifest["caps"][cap][role] = bound_file(peer)
        path = root / "synthetic-fixture-manifest.json"
        path.write_text(json.dumps(manifest))
        report = run(root, path)
        assert report["mode"] == "qso_lrg"
        output = {}
        for cap, sides in report["caps"].items():
            output[cap] = {}
            assert sides["matched_ids_across_latitudes"] == {"tracer": 0, "random": 0}
            assert sides["matched_ids_across_data_and_random_roles"] == 0
            for side in ("low", "high"):
                result = sides[side]
                output[cap][side] = {}
                for key in ("data", "random"):
                    group = result[key]
                    classes = [group[k] for k in ("coincident_3d", "same_angle_shifted_redshift",
                                                 "conflicting_angles")]
                    assert classes == [1, 1, 1]
                    assert group["radial_weighted_rms_hinv_mpc"] > 0
                    output[cap][side][key] = classes
        manifest["caps"]["NGC"]["random"]["sha256"] = "0" * 64
        path.write_text(json.dumps(manifest))
        try:
            bind_lrg(root, path)
        except ValueError as error:
            assert "receipt digest mismatch" in str(error)
        else:
            raise AssertionError("Altered synthetic manifest digest was accepted")
        manifest["realization"] = "reserved-example"
        path.write_text(json.dumps(manifest))
        try:
            bind_lrg(root, path)
        except ValueError as error:
            assert "must designate public development mock 1" in str(error)
        else:
            raise AssertionError("Nondevelopment mock was accepted")

    return dict(scope="public mock-1 QSO bytes plus synthetic same-identity peers",
                classes=["coincident_3d", "same_angle_shifted_redshift", "conflicting_angles"],
                results=output, bad_digest_rejected=True, out_of_scope_realization_rejected=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("qso_directory", type=Path)
    parser.add_argument("scratch", type=Path)
    args = parser.parse_args()
    print(json.dumps(test(args.qso_directory.resolve(), args.scratch.resolve()), indent=2, allow_nan=False))
