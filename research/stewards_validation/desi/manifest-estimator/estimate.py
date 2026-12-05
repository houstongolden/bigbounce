"""Run an explicitly development-weighted two-cap fit on caller-supplied local catalogs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
FIT = HERE.parent / "fit-dev"
sys.path.insert(0, str(FIT))
POLICY = "fa306e1033198249a0a77551b35e8766994418f2985968835fc5a2b0aebc8021"
CAPS = ("NGC", "SGC")


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key")
    return result


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def identity(path):
    s = path.stat()
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns


def inputs(manifest, root, doc=None):
    if doc is None:
        doc = json.loads(manifest.read_text(), object_pairs_hook=unique)
    name = doc["realization"]
    keys = {"version","realization","policy_sha256","caps"}
    versions = {"two-cap-local/v1": keys, "two-cap-joint-development/v1": keys | {"covariance"}}
    if (set(doc) != versions.get(doc["version"]) or doc["policy_sha256"] != POLICY or
        checksum(HERE/"development-policy.json") != POLICY or set(doc["caps"]) != set(CAPS) or
        not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", name)):
        raise ValueError("invalid manifest header")
    known = json.loads((HERE.parent/"pilot/results.json").read_text())["files"]
    known_hashes = {v["sha256"] for v in known.values()}
    files, stats, hashes = {}, {}, set()
    for cap in CAPS:
        rows = doc["caps"][cap]
        if set(rows) != {"tracer","random"}:
            raise ValueError("each cap needs tracer and random")
        for role, suffix in (("tracer","clustering.dat.fits"),("random","0_clustering.ran.fits")):
            row = rows[role]
            rel = Path(row["path"])
            basename = f"QSO_ffa_{cap}_{suffix}"
            digest = row["sha256"]
            if (set(row) != {"path","sha256"} or rel.is_absolute() or ".." in rel.parts or
                rel.name != basename or not re.fullmatch("[0-9a-f]{64}", digest) or digest in hashes):
                raise ValueError("invalid or swapped cap/role/path/hash")
            if name == "mock1" and digest != known[basename]["sha256"]:
                raise ValueError("hash differs from released mock1")
            if name != "mock1" and digest in known_hashes:
                raise ValueError("released mock1 input relabeled")
            path = (root/rel).resolve(strict=True)
            if not path.is_relative_to(root.resolve()) or not path.is_file():
                raise ValueError("catalog must be a local file under root")
            before = identity(path)
            if checksum(path) != digest or identity(path) != before:
                raise ValueError(f"changed or corrupt {basename}")
            files[cap, role] = path
            stats[path] = before
            hashes.add(digest)
    return name, files, stats


def fit_bands(bands, covariance=None, training_hashes=()):
    import numpy as np
    from matched_response import background, kernel, forward_basis, fit
    _, rate = background()
    policy = json.loads((HERE/"development-policy.json").read_text())
    fits, bases, targets = {}, [], []
    for side in ("low","high"):
        operators, target = [], []
        for cap in CAPS:
            band = bands[f"{cap}_{side}"]
            stem = f"window-mock1-{cap}-{side}"
            matrix, kin, kout, digest = kernel(stem)
            if digest != policy["windows"][stem]:
                raise ValueError("development window checksum mismatch")
            for k in kout:
                np.testing.assert_allclose(k,band["k"],atol=1e-14,rtol=0)
            operators.append(forward_basis(kin,matrix,rate))
            target.extend([band["P0"],band["P2"]])
        target = np.asarray(target).ravel()
        basis = np.concatenate(operators,axis=1)
        if covariance is None:
            fits[side] = fit(basis,target,np.ones(target.size,dtype=bool))
        else:
            bases.append(basis)
            targets.append(target)
    if covariance is not None:
        from joint_gls import solve
        from covariance_package import vector_hash
        target = np.concatenate(targets)
        if vector_hash(target) in training_hashes:
            raise ValueError("fit bandpowers overlap a training row")
        return solve(bases,target,covariance)
    return fits


def verify_mock1(bands, fits):
    import numpy as np
    refs = json.loads((FIT/"fft-full.json").read_text())["splits"]
    max_power_error = 0.
    for key, row in bands.items():
        for field in ("n_data","n_random","nmodes"):
            np.testing.assert_array_equal(row[field],refs[key][field])
        for field in ("k","alpha","wnorm","shotnoise","sum_data","sum_random","P0","P2"):
            np.testing.assert_allclose(row[field],refs[key][field],rtol=2e-9,atol=1e-7)
            if field in ("P0","P2"):
                max_power_error = max(max_power_error,float(np.max(np.abs(np.array(row[field])-refs[key][field]))))
    for ref in json.loads((FIT/"mock1-development-fit.json").read_text())["results"]:
        if ref["latitude"] == ref["window"] and ref["excluded_low_bins"] == 0:
            result = fits[ref["latitude"]]
            np.testing.assert_allclose(result["fnl"],ref["fnl"],rtol=0,atol=.003)
            np.testing.assert_allclose(result["b"],ref["b"],rtol=0,atol=1e-6)
    print(json.dumps(dict(max_abs_power_error=max_power_error, fits=fits)), file=sys.stderr)


def publish(path, data):
    # Link atomically without replacing a previous successful or unrelated file.
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
        tmp.write(data)
        staging = Path(tmp.name)
    try:
        try:
            os.link(staging,path)
        except FileExistsError:
            if path.read_bytes() != data:
                raise
    finally:
        staging.unlink()


def main():
    start = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("--catalog-root",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check-mock1",action="store_true")
    mode.add_argument("--export-bandpowers",action="store_true",help="write an unfitted native training row")
    args = parser.parse_args()
    manifest_bytes = args.manifest.read_bytes()
    doc = json.loads(manifest_bytes,object_pairs_hook=unique)
    name, files, stats = inputs(args.manifest,args.catalog_root,doc)
    covariance, training_hashes = None, ()
    if args.export_bandpowers and doc["version"] != "two-cap-local/v1":
        raise ValueError("native export needs a covariance-free acquisition manifest")
    if doc["version"] == "two-cap-joint-development/v1":
        from covariance_package import load
        covariance, training_hashes = load(args.manifest.parent,doc["covariance"],name,
                                          [doc["caps"][cap]["tracer"]["sha256"] for cap in CAPS])
        if args.check_mock1:
            raise ValueError("archived fits require the original equal-weight policy")
    if args.check_mock1 and name != "mock1":
        raise ValueError("archive check requires released mock1")
    from catalog_reduction import reduce_catalogs
    bands = {f"{cap}_{side}":reduce_catalogs(files[cap,"tracer"],files[cap,"random"],side)
             for cap in CAPS for side in ("low","high")}
    if any(identity(path) != old for path,old in stats.items()):
        raise ValueError("input changed during reduction")
    if args.export_bandpowers:
        from native_rows import export, serialize
        publish(args.output,serialize(export(doc,manifest_bytes,bands)))
        return
    fits = fit_bands(bands,covariance,training_hashes)
    if covariance is not None:
        print(json.dumps(dict(covariance_sha256=doc["covariance"]["sha256"],fits=fits)),file=sys.stderr)
    if args.check_mock1:
        verify_mock1(bands,fits)
    if any(identity(path) != old for path,old in stats.items()):
        raise ValueError("input changed during reduction")
    publish(args.output, f"realization,high,low\n{name},{fits['high']['fnl']:.12g},{fits['low']['fnl']:.12g}\n".encode())
    if args.check_mock1:
        native_seconds = sum(row["load_wall_seconds"] + row["fft_wall_seconds"] for row in bands.values())
        print(json.dumps(dict(input_bytes=sum(item[2] for item in stats.values()),
                              native_wall_seconds=native_seconds, total_wall_seconds=time.monotonic()-start,
                              peak_rss_bytes_macos=max(row["peak_rss_bytes_macos"] for row in bands.values()))),
              file=sys.stderr)



if __name__ == "__main__":
    main()
