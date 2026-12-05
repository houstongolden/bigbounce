"""Audit shared integer identities in the open DESI FFA mock-1 catalogs."""

import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

from astropy.coordinates import SkyCoord
from astropy.io import fits
import numpy as np

from qso_overlap import bind_inputs
from catalog_reduction import CHI, GRID

CAPS = ("NGC", "SGC")
ROLES = ("tracer", "random")
SIDES = ("low", "high")
REQUIRED_FIELDS = {"TARGETID", "RA", "DEC", "Z", "WEIGHT", "WEIGHT_FKP"}


@dataclass
class Selection:
    ids: np.ndarray
    coordinates: np.ndarray
    weights: np.ndarray


def duplicate_free(ids):
    if ids.dtype.kind != "i" or ids.dtype.itemsize != 8:
        raise ValueError("Expected lossless signed 64-bit TARGETID")
    if len(np.unique(ids)) != len(ids):
        raise ValueError("TARGETID repeats inside a selected input")


def read_selection(path):
    chunks = {side: [] for side in SIDES}
    with fits.open(path, memmap=True) as source:
        rows = source[1].data
        if not REQUIRED_FIELDS.issubset(rows.names):
            raise ValueError("Catalog lacks required FFA clustering columns")
        ids = np.asarray(rows["TARGETID"])
        if ids.dtype.kind != "i" or ids.dtype.itemsize != 8:
            raise ValueError("Expected lossless signed 64-bit TARGETID")
        for offset in range(0, len(rows), 200_000):
            batch = rows[offset:offset+200_000]
            mask = (batch["Z"] > 0.8) & (batch["Z"] < 1.1)
            columns = np.column_stack([batch[name][mask] for name in ("RA", "DEC", "Z")]).astype(float)
            weight = batch["WEIGHT"][mask].astype(float) * batch["WEIGHT_FKP"][mask].astype(float)
            targets = ids[offset:offset+len(batch)][mask]
            angle_valid = ((columns[:, 0] >= 0) & (columns[:, 0] < 360)
                           & (columns[:, 1] >= -90) & (columns[:, 1] <= 90))
            if not (angle_valid.all() and np.isfinite(weight).all() and (weight >= 0).all()):
                raise ValueError("Invalid coordinates or weights in the selected redshift interval")
            sky = SkyCoord(columns[:, 0], columns[:, 1], unit="deg")
            high = np.abs(sky.galactic.b.deg) > 40
            for side, keep in (("low", ~high), ("high", high)):
                chunks[side].append((targets[keep], columns[keep], weight[keep]))
    if any(not parts for parts in chunks.values()):
        raise ValueError("Empty FITS catalog")
    result = {
        side: Selection(*(np.concatenate(field, axis=0) for field in zip(*parts)))
        for side, parts in chunks.items()
    }
    duplicate_free(np.concatenate([result[side].ids for side in SIDES]))
    return result


def statistics(a, b):
    duplicate_free(a.ids)
    duplicate_free(b.ids)
    _, left, right = np.intersect1d(a.ids, b.ids, return_indices=True, assume_unique=True)
    first, second = a.coordinates[left], b.coordinates[right]
    angular = np.equal(first[:, :2], second[:, :2]).all(axis=1)
    identical = angular & (first[:, 2] == second[:, 2])
    radial = angular & ~identical
    products = a.weights[left] * b.weights[right]
    radial_weights = products[radial]
    displacement = (np.interp(first[radial, 2], GRID, CHI) - np.interp(second[radial, 2], GRID, CHI))
    weighted_square = float(np.dot(radial_weights, displacement ** 2))
    radial_weight = float(radial_weights.sum())
    return dict(
        left_count=len(a.ids), right_count=len(b.ids), matched_ids=len(left),
        coincident_3d=int(identical.sum()), same_angle_shifted_redshift=int(radial.sum()),
        conflicting_angles=int((~angular).sum()),
        weight_product_coincident=float(products[identical].sum()),
        weight_product_shifted_redshift=radial_weight,
        weight_product_conflicting_angles=float(products[~angular].sum()),
        radial_weighted_rms_hinv_mpc=float(np.sqrt(weighted_square / radial_weight)) if radial_weight else None,
        radial_monopole_white_approximation_bound_at_k_0p02=0.02**2 * weighted_square / (6 * radial_weight)
        if radial_weight else None,
    )


def bind_lrg(root, manifest_file):
    document = json.loads(manifest_file.read_text())
    if document.get("realization") != "mock1" or document.get("purpose") != "development":
        raise ValueError("LRG manifest must designate public development mock 1")
    if set(document.get("caps", {})) != set(CAPS):
        raise ValueError("LRG manifest needs both Galactic caps")
    paths = {}
    for cap in CAPS:
        entries = document["caps"][cap]
        if set(entries) != set(ROLES):
            raise ValueError(f"LRG {cap} must contain one tracer and one random file")
        names = dict(tracer=f"LRG_ffa_{cap}_clustering.dat.fits",
                     random=f"LRG_ffa_{cap}_0_clustering.ran.fits")
        paths[cap] = {}
        for role, name in names.items():
            entry = entries[role]
            path = root / name
            if entry.get("path") != name or path.resolve() != path:
                raise ValueError("LRG names must resolve to the named files inside the catalog directory")
            with path.open("rb") as stream:
                actual = hashlib.file_digest(stream, "sha256").hexdigest()
            if entry.get("sha256") != actual:
                raise ValueError(f"LRG receipt digest mismatch for {name}")
            paths[cap][role] = path
    return document["caps"], paths


def match_count(left, right):
    return len(np.intersect1d(left.ids, right.ids, assume_unique=True))


def audit_cap(left, right, self_control):
    output = {}
    for side in SIDES:
        groups = {role: statistics(left[role][side], right[role][side]) for role in ROLES}
        totals = {role: [float(side_catalog[role][side].weights.sum()) for side_catalog in (left, right)]
                  for role in ROLES}
        if min(totals["random"]) <= 0:
            raise ValueError("Empty or zero-weight random half")
        alpha = [data / random for data, random in zip(totals["tracer"], totals["random"])]
        random_noise = alpha[0] * alpha[1] * groups["random"]["weight_product_coincident"]
        data_noise = groups["tracer"]["weight_product_coincident"]
        if self_control:
            for role, record in groups.items():
                inputs = left[role][side]
                assert record["coincident_3d"] == len(inputs.ids)
                assert record["same_angle_shifted_redshift"] == record["conflicting_angles"] == 0
                np.testing.assert_allclose(record["weight_product_coincident"],
                                           np.square(inputs.weights).sum(), rtol=1e-12)
        output[side] = dict(data=groups["tracer"], random=groups["random"],
                            sums_of_weights=totals, alpha=alpha,
                            candidate_white_random=random_noise, candidate_white_data=data_noise,
                            candidate_white_total_per_order=random_noise + data_noise)
    cross_latitude = {role: (
        match_count(left[role]["low"], right[role]["high"])
        + match_count(left[role]["high"], right[role]["low"])
    ) for role in ROLES}
    mixed_role = sum(
        match_count(left["tracer"][side_a], right["random"][side_b])
        + match_count(left["random"][side_a], right["tracer"][side_b])
        for side_a in SIDES for side_b in SIDES
    )
    return dict(**output, matched_ids_across_latitudes=cross_latitude,
                matched_ids_across_data_and_random_roles=mixed_role)


def check_fixture():
    ids = np.array([2**61 + i for i in (0, 1, 2, 3)], dtype=np.int64)
    a = Selection(ids, np.array([[12., 23., .9], [9., 11., .9], [18., 22., 1.0], [1., 2., .95]]),
                  np.array([1., 2., 3., 4.]))
    b = Selection(ids[[2, 0, 3, 1]] + [0, 0, 5, 0],
                  np.array([[19., 22., 1.0], [12., 23., .9], [1., 2., .95], [9., 11., 1.0]]),
                  np.array([5., 2., 4., 7.]))
    result = statistics(a, b)
    assert (result["matched_ids"], result["coincident_3d"], result["same_angle_shifted_redshift"],
            result["conflicting_angles"]) == (3, 1, 1, 1)
    assert [result[key] for key in ("weight_product_coincident", "weight_product_shifted_redshift",
                                    "weight_product_conflicting_angles")] == [2.0, 14.0, 15.0]
    assert result["radial_weighted_rms_hinv_mpc"] > 0
    for invalid in (ids.astype(float), ids[[0, 0, 1, 2]]):
        try:
            statistics(a, Selection(invalid, b.coordinates, b.weights))
        except ValueError:
            continue
        raise AssertionError("Invalid identity fixture was accepted")
    return result


def run(root, lrg_manifest):
    checks = check_fixture()
    manifest, qso = bind_inputs(root)
    cross_tracer = lrg_manifest is not None
    if cross_tracer:
        lrg_digests, lrg = bind_lrg(root, lrg_manifest)
    else:
        lrg_digests, lrg = None, None

    output = {}
    for cap in CAPS:
        left = {role: read_selection(qso[cap][role]) for role in ROLES}
        right = {role: read_selection(lrg[cap][role]) for role in ROLES} if cross_tracer else left
        output[cap] = audit_cap(left, right, self_control=not cross_tracer)
    return dict(realization="mock1", mode="qso_lrg" if cross_tracer else "qso_self_control",
                qso_inputs=manifest["caps"], lrg_inputs=lrg_digests, synthetic_match_fixture=checks, caps=output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--qso-self-control", action="store_true")
    mode.add_argument("--lrg-manifest", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.catalog_dir.resolve(), args.lrg_manifest), indent=2, allow_nan=False))
