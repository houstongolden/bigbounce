"""Class-specific reference agreement and abstention in the released catalogue."""
from hashlib import file_digest
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent
INPUTS = {
    "catalog.parquet": "139b761fbeafb34306a0cec60967226c18dc84295285f8317ce3d3af3d28bdf3",
    "gz1-table2.csv.gz": "5121e43f502856c9f73e31934a6e7d7282669c3ae065564a31f5d5115f45541d",
    "gz1-table5.csv.gz": "f2baeae8ebae6b214b03c45579b0962812c4191d67a5755800989e95f033b363",
}
for name, digest in INPUTS.items():
    with (ROOT / name).open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"Input checksum mismatch: {name}")
TOL = 2 * np.sin(np.deg2rad(1 / 3600) / 2)
COLUMNS = ["object_id", "ra_deg", "dec_deg", "class_eq", "primary_hc", "raw_flip_qc_unsafe"]

def winding(cw, ccw, cut):
    return np.select([cw > cut, ccw > cut], [1, -1], default=0)

def load_reference():
    standard = pd.read_csv(ROOT / "gz1-table2.csv.gz", usecols=["OBJID", "RA", "DEC", "P_CW", "P_ACW"])
    standard["winding"] = winding(standard.P_CW, standard.P_ACW, .60)
    mirrors = pd.read_csv(ROOT / "gz1-table5.csv.gz",
                         usecols=["OBJID","RA","DEC","NVOTE_MR1","NVOTE_MR2",
                                  "P_CW_MR1","P_ACW_MR1","P_CW_MR2","P_ACW_MR2"])
    raw_one = winding(mirrors.P_CW_MR1, mirrors.P_ACW_MR1, .70)
    raw_two = winding(mirrors.P_CW_MR2, mirrors.P_ACW_MR2, .70)
    both = (mirrors.NVOTE_MR1 >= 20) & (mirrors.NVOTE_MR2 >= 20) & (raw_one == raw_two) & (raw_one != 0)
    mirrored = mirrors.loc[both, ["OBJID","RA","DEC"]].copy()
    mirrored["winding"] = -raw_one[both]
    standard = standard.loc[standard.winding != 0, ["OBJID","RA","DEC","winding"]].copy()
    assert standard.OBJID.is_unique and mirrored.OBJID.is_unique
    common = mirrored.merge(standard, on="OBJID", suffixes=("_mirror","_std"))
    agrees = common.winding_mirror == common.winding_std
    assert len(agrees) > 0 and agrees.mean() > .75, "Check published mirror orientation convention"
    return standard, mirrored, {"common": len(common), "agreement_after_parity_reversal": float(agrees.mean())}

def coords(frame):
    ra = frame.RA.str.split(":", expand=True).astype(float).to_numpy()
    dec = frame.DEC.str.strip().str.split(":", expand=True).astype(float).to_numpy()
    ra_deg = 15 * (ra[:,0] + ra[:,1]/60 + ra[:,2]/3600)
    sign = np.where(frame.DEC.str.strip().str.startswith("-"), -1, 1)
    dec_deg = sign * (np.abs(dec[:,0]) + dec[:,1]/60 + dec[:,2]/3600)
    return xyz(ra_deg, dec_deg)

def xyz(ra, dec):
    rad, decr = np.deg2rad(ra), np.deg2rad(dec)
    return np.stack([np.cos(rad)*np.cos(decr), np.sin(rad)*np.cos(decr), np.sin(decr)], axis=1)

def matched_rows(references):
    indices = [coords(frame) for frame in references]
    collected = [[] for _ in references]
    reader = pq.ParquetFile(ROOT / "catalog.parquet")
    assert reader.metadata.num_rows == 8_474_531
    for batch in reader.iter_batches(batch_size=250_000, columns=COLUMNS):
        catalogue = batch.to_pandas()
        tree = cKDTree(xyz(catalogue.ra_deg, catalogue.dec_deg))
        for j, index in enumerate(indices):
            distances, nearest = tree.query(index, k=2, distance_upper_bound=TOL)
            keep = np.isfinite(distances)
            reference_id, neighbor = np.nonzero(keep)
            if not len(reference_id):
                continue
            rows = catalogue.iloc[nearest[reference_id, neighbor]].copy()
            rows["reference_id"] = reference_id
            collected[j].append(rows)
    for reference, pieces in zip(references, collected):
        if not pieces:
            raise ValueError("No cross-match candidates")
        matches = pd.concat(pieces, ignore_index=True)
        multiple = matches.reference_id.duplicated(keep=False)
        ambiguous_refs = matches.loc[multiple, "reference_id"].nunique()
        matches = matches.loc[~multiple].copy()
        shared = matches.object_id.duplicated(keep=False)
        duplicates = int(shared.sum())
        matches = matches.loc[~shared].copy()
        matches["reference"] = reference.winding.to_numpy()[matches.reference_id.to_numpy()]
        yield matches, {"references": len(reference), "matched": len(matches),
                        "ambiguous_references_excluded": int(ambiguous_refs), "shared_object_references_excluded": duplicates}

def effect(frame, strict):
    labels = frame.class_eq.astype(str)
    assert set(labels.unique()) <= {"CW","CCW","NOT_SPIRAL"}, set(labels.unique())
    prediction = np.select([labels == "CW", labels == "CCW"], [1, -1], default=0)
    if strict:
        prediction = np.where(frame.primary_hc & ~frame.raw_flip_qc_unsafe, prediction, 0)
    reference = frame.reference.to_numpy()
    counts = {label: [int(((reference == y) & (prediction == prediction_value)).sum())
                      for prediction_value in (1,-1,0)] for label,y in [("CW",1),("ACW",-1)]}
    matrix = np.array([counts["CW"], counts["ACW"]], dtype=float)
    if not matrix.sum() or (matrix.sum(axis=1) == 0).any():
        return {"n":len(frame),"counts":counts}
    rate = matrix / matrix.sum(axis=1,keepdims=True)
    accept = rate[:, :2].sum(axis=1)
    signed = rate[:,0] - rate[:,1]
    midpoint, selection_slope = accept.mean(), (accept[0]-accept[1])/2
    offset, response = signed.mean(), (signed[0]-signed[1])/2
    if midpoint == 0:
        return {"n": len(frame), "counts": counts, "accept_CW": 0.0, "accept_ACW": 0.0}
    conditional = response/midpoint - offset*selection_slope/midpoint**2
    step = 1e-5
    numeric = ((offset+step*response)/(midpoint+step*selection_slope)
              -(offset-step*response)/(midpoint-step*selection_slope))/(2*step)
    assert np.isclose(conditional, numeric)
    return {"n":len(frame),"counts":counts,"accept_CW":float(accept[0]),"accept_ACW":float(accept[1]),
            "unconditional_signed_response":float(response),"unconditional_signed_offset":float(offset),
            "accepted_response_at_equal_reference_prevalence":float(conditional)}

standard, mirrored, orientation_check = load_reference()
report = {"inputs": INPUTS, "mirror_convention_check": orientation_check, "cohorts": {}}
for name, (frame, matching) in zip(["standard","mirror_consistent"],matched_rows([standard,mirrored])):
    rows = {"all": frame, "north_of_32": frame[frame.dec_deg > 32], "south_of_or_at_32": frame[frame.dec_deg <= 32]}
    report["cohorts"][name] = {"matching": matching, "strata": {
        region: {"released_labels":effect(group, False), "strict_hc":effect(group, True)}
        for region,group in rows.items()
    }}
(ROOT / "calibration-pilot.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
print(json.dumps({name: {"matching": cohort["matching"], "all": cohort["strata"]["all"]}
                  for name,cohort in report["cohorts"].items()},indent=2))
print("Mirror orientation:",orientation_check)
