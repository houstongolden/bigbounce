"""Package a declared, independent training ensemble for the development joint fit."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re

import numpy as np

from estimate import POLICY, publish, unique

ORDER = [f"{side}.{cap}.P{ell}.bin{i}" for side in ("low","high")
         for cap in ("NGC","SGC") for ell in (0,2) for i in range(9)]
VERSION = "development-sample-covariance/v1"
METHOD = "centered sample covariance, ddof=1; no shrinkage or inverse rescaling"


def read_bound(root, ref):
    if set(ref) != {"path","sha256"} or not re.fullmatch("[0-9a-f]{64}",ref["sha256"]):
        raise ValueError("invalid file reference")
    path = Path(ref["path"])
    if path.is_absolute() or not (root/path).resolve().is_relative_to(root.resolve()):
        raise ValueError("file outside package")
    data = (root/path).read_bytes()
    if hashlib.sha256(data).hexdigest() != ref["sha256"]:
        raise ValueError("file checksum mismatch")
    return data


def validate_ids(ids):
    if (len(ids) < 73 or len(set(ids)) != len(ids) or
        any(not isinstance(name,str) or not re.fullmatch("[A-Za-z0-9][A-Za-z0-9_.-]{0,63}",name) for name in ids)):
        raise ValueError("need at least 73 uniquely identified training realizations")


def vector_hash(vector):
    # Canonical little-endian float64 and a single encoding for zero.
    data = np.asarray(vector,dtype="<f8").copy()
    data[data == 0.] = 0.
    return hashlib.sha256(data.tobytes()).hexdigest()


def validate(matrix):
    if matrix.shape != (72,72) or not np.isfinite(matrix).all() or not np.array_equal(matrix,matrix.T):
        raise ValueError("invalid 72-coordinate symmetric covariance")
    if np.linalg.matrix_rank(matrix) != 72:
        raise ValueError("numerically singular covariance")
    np.linalg.cholesky(matrix)


def build(manifest):
    raw = manifest.read_bytes()
    doc = json.loads(raw,object_pairs_hook=unique)
    from native_rows import ACQUISITION, ROSTER, read_roster
    lineage = None
    if doc["version"] == ROSTER:
        ids,raw_csv,lineage=read_roster(doc,manifest.parent)
        kind="development-mocks"
    else:
        keys = {"version","measurement_policy_sha256","training_kind","provenance","independent_realization_ids","ensemble"}
        if (set(doc) != keys or doc["version"] != "training-bandpowers/v1" or
            doc["measurement_policy_sha256"] != POLICY or doc["training_kind"] not in ("synthetic","development-mocks") or
            not isinstance(doc["provenance"],str) or not doc["provenance"].strip()):
            raise ValueError("invalid training manifest")
        ids = doc["independent_realization_ids"]
        validate_ids(ids)
        raw_csv=read_bound(manifest.parent,doc["ensemble"])
        kind=doc["training_kind"]
    rows=csv.reader(io.StringIO(raw_csv.decode()))
    if next(rows) != ["realization",*ORDER]:
        raise ValueError("bandpower coordinate order mismatch")
    data = []
    for expected,row in zip(ids,rows,strict=True):
        if len(row) != 73 or row[0] != expected:
            raise ValueError("training realization/order mismatch")
        data.append([float(x) for x in row[1:]])
    data = np.asarray(data)
    if not np.isfinite(data).all() or len(np.unique(data,axis=0)) != len(ids):
        raise ValueError("nonfinite or duplicated training vector")
    matrix = np.cov(data,rowvar=False,ddof=1)
    validate(matrix)
    return dict(version=VERSION, measurement_policy_sha256=POLICY, method=METHOD,
                training_manifest_sha256=hashlib.sha256(raw).hexdigest(),
                ensemble_sha256=hashlib.sha256(raw_csv).hexdigest(),training_kind=kind,
                provenance=doc["provenance"],independent_realization_ids=ids,coordinates=ORDER,
                training_vector_sha256=[vector_hash(row) for row in data],covariance=matrix.tolist(),
                **({"native_training_rows":lineage,"acquisition_sha256":ACQUISITION} if lineage is not None else {}))


def load(manifest_root, ref, target_id, target_tracers=()):
    doc = json.loads(read_bound(manifest_root,ref),object_pairs_hook=unique)
    if (doc["version"] != VERSION or doc["measurement_policy_sha256"] != POLICY or doc["method"] != METHOD or
        doc["coordinates"] != ORDER or doc["training_kind"] not in ("synthetic","development-mocks") or
        not doc["provenance"] or any(not re.fullmatch("[0-9a-f]{64}",doc[k]) for k in ("ensemble_sha256","training_manifest_sha256"))):
        raise ValueError("covariance package policy or order mismatch")
    ids = doc["independent_realization_ids"]
    validate_ids(ids)
    if target_id in ids:
        raise ValueError("fit realization overlaps training")
    if "native_training_rows" in doc:
        from native_rows import ACQUISITION
        if doc.get("acquisition_sha256") != ACQUISITION:
            raise ValueError("native fit and training acquisition differ")
        trained = doc["native_training_rows"]
        if [r["realization"] for r in trained] != ids:
            raise ValueError("invalid native provenance")
        if set(target_tracers).intersection(r["catalog_sha256"][cap]["tracer"] for r in trained for cap in ("NGC","SGC")):
            raise ValueError("fit tracer overlaps native covariance training")
    matrix = np.asarray(doc["covariance"],dtype=float)
    validate(matrix)
    hashes = doc["training_vector_sha256"]
    if (len(hashes) != len(ids) or len(set(hashes)) != len(hashes) or
        any(not re.fullmatch("[0-9a-f]{64}",x) for x in hashes)):
        raise ValueError("invalid training row digests")
    return matrix, hashes


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("training_manifest",type=Path)
    p.add_argument("output",type=Path)
    args = p.parse_args()
    publish(args.output,(json.dumps(build(args.training_manifest),allow_nan=False)+"\n").encode())
