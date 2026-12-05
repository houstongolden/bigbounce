"""Portable row and predeclared development training roster for native bandpowers."""
import csv
import hashlib
import io
import json
import re
from pathlib import Path

import numpy as np

from covariance_package import ORDER, read_bound, validate_ids, vector_hash
from estimate import CAPS, POLICY, unique

ACQUISITION = "d8a943c7af726689c8e6a3262b024c416fc79f84b45d49a9e6cc30e5ccb882a1"
ROW = "native-bandpower-row/v1"
ROSTER = "native-training-roster/v1"
ROLES = ("tracer","random")


def serialize(obj):
    return (json.dumps(obj,allow_nan=False,sort_keys=True,indent=2)+"\n").encode()


def export(doc, manifest_bytes, bands):
    policy_file=Path(__file__).with_name("native-acquisition.json")
    reducer=policy_file.parent.parent/"fit-dev/catalog_reduction.py"
    policy=policy_file.read_bytes()
    if (hashlib.sha256(policy).hexdigest()!=ACQUISITION or
        hashlib.sha256(reducer.read_bytes()).hexdigest()!=json.loads(policy)["catalog_reducer_sha256"]):
        raise ValueError("native acquisition policy or reducer changed")
    powers=[]
    for side in ("low","high"):
        for cap in CAPS:
            row=bands[f"{cap}_{side}"]
            for field in ("P0","P2"):
                block=np.asarray(row[field],dtype=float)
                if block.shape!=(9,) or not np.isfinite(block).all():
                    raise ValueError("invalid native spectrum")
                powers.extend(block.tolist())
    return dict(version=ROW,acquisition_sha256=ACQUISITION, realization=doc["realization"],measurement_policy_sha256=POLICY,
                catalog_manifest_sha256=hashlib.sha256(manifest_bytes).hexdigest(),
                catalog_sha256={cap:{k:doc["caps"][cap][k]["sha256"] for k in ROLES} for cap in CAPS},
                coordinates=ORDER,values=powers,vector_sha256=vector_hash(powers))


def read_roster(doc,root):
    if (set(doc)!={"version","measurement_policy_sha256","acquisition_sha256","provenance","rows"} or
        doc["acquisition_sha256"]!=ACQUISITION or doc["measurement_policy_sha256"]!=POLICY or not isinstance(doc["provenance"],str) or not doc["provenance"].strip()):
        raise ValueError("invalid native training roster")
    ids=[r["realization"] for r in doc["rows"]]
    validate_ids(ids)
    table=io.StringIO()
    writer=csv.writer(table,lineterminator="\n")
    writer.writerow(["realization",*ORDER])
    seen_tracers=set()
    seen_roles={}
    lineage=[]
    for entry in doc["rows"]:
        if set(entry)!={"realization","catalog_manifest_sha256","row"}:
            raise ValueError("invalid roster entry")
        row=json.loads(read_bound(root,entry["row"]),object_pairs_hook=unique)
        if (row["version"]!=ROW or row["realization"]!=entry["realization"] or row["coordinates"]!=ORDER or
            row["acquisition_sha256"]!=ACQUISITION or row["measurement_policy_sha256"]!=POLICY or row["catalog_manifest_sha256"]!=entry["catalog_manifest_sha256"] or
            not re.fullmatch("[0-9a-f]{64}",row["catalog_manifest_sha256"])):
            raise ValueError("row identity, order or acquisition mismatch")
        values=np.asarray(row["values"],dtype=float)
        if values.shape!=(72,) or not np.isfinite(values).all() or vector_hash(values)!=row["vector_sha256"]:
            raise ValueError("row vector mismatch")
        refs=row["catalog_sha256"]
        if set(refs)!=set(CAPS) or any(set(refs[cap])!=set(ROLES) for cap in CAPS):
            raise ValueError("incomplete catalog digests")
        for cap in CAPS:
            for role in ROLES:
                h=refs[cap][role]
                if (not re.fullmatch("[0-9a-f]{64}",h) or seen_roles.setdefault(h,(cap,role))!=(cap,role)
                    or role=="tracer" and h in seen_tracers):
                    raise ValueError("reused tracer or conflicting input role")
                if role=="tracer":
                    seen_tracers.add(h)
        lineage.append(dict(**entry,catalog_sha256=refs))
        writer.writerow([row["realization"],*values.tolist()])
    return ids,table.getvalue().encode(),lineage
