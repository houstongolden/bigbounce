"""Audit donor identity and exact radial reuse in the public FFA mock1."""
import argparse
import hashlib
import json
from pathlib import Path

from astropy.coordinates import SkyCoord
from astropy.io import fits
import numpy as np

CAPS = ("NGC", "SGC")
TRACERS = ("LRG", "QSO")
FIELDS = ("Z", "WEIGHT", "WEIGHT_FKP", "PHOTSYS")
COUNTS = ("random_rows", "known_donor", "same_cap", "same_photsys", "exact_z",
          "exact_weight", "exact_fkp", "exact_fkp_total", "exact_z_wrong_donor",
          "opposite_latitude_side")
CHUNK = 200_000
PERTURBATION = 0.001


def filename(tracer, cap, is_random):
    ending = "_0_clustering.ran.fits" if is_random else "_clustering.dat.fits"
    return f"{tracer}_ffa_{cap}{ending}"


def bind(root, manifest):
    expected = {}
    for line in manifest.read_text().splitlines():
        parts = line.split(maxsplit=1)
        if len(parts) == 2:
            digest, name = parts
            expected[name.removeprefix("*").removeprefix("./")] = digest
    used = {}
    for tracer in TRACERS:
        for cap in CAPS:
            for random in (False, True):
                name = filename(tracer, cap, random)
                path = root / name
                if path.resolve() != path or not path.is_file() or name not in expected:
                    raise ValueError(f"Missing or unbound catalog {name}")
                with path.open("rb") as stream:
                    digest = hashlib.file_digest(stream, "sha256").hexdigest()
                if expected[name] != digest:
                    raise ValueError(f"SHA-256 mismatch for {name}")
                used[name] = digest
    return used


def latitude_side(rows):
    sky = SkyCoord(np.asarray(rows["RA"]), np.asarray(rows["DEC"]), unit="deg")
    return np.abs(sky.galactic.b.deg) > 40.


def read_donors(root, tracer):
    pieces = []
    for cap_index, cap in enumerate(CAPS):
        with fits.open(root / filename(tracer, cap, False), memmap=True) as hdu:
            rows = hdu[1].data
            ids = np.asarray(rows["TARGETID"])
            if ids.dtype.kind != "i" or ids.dtype.itemsize != 8:
                raise ValueError("Expected lossless signed data TARGETID")
            pieces.append(dict(id=ids.copy(), cap=np.full(len(ids), cap_index, dtype=np.uint8),
                               high_lat=latitude_side(rows),
                               **{field: np.array(rows[field]) for field in FIELDS}))
    combined = {key: np.concatenate([rows[key] for rows in pieces]) for key in pieces[0]}
    order = np.argsort(combined["id"])
    sorted_columns = {name: values[order] for name, values in combined.items()}
    keys = sorted_columns["id"]
    if (keys[0] <= -2**53 or keys[-1] >= 2**53 or np.any(keys[1:] <= keys[:-1])):
        raise ValueError(f"Ambiguous or out-of-range {tracer} data donor identifiers")
    return sorted_columns


def donor_keys(stored):
    if stored.dtype.kind == "i" and stored.dtype.itemsize <= 8:
        return stored.astype(np.int64, copy=False)
    if stored.dtype.kind == "f" and stored.dtype.itemsize == 8:
        if (np.isfinite(stored).all() and (np.abs(stored) < 2**53).all()
                and np.equal(stored, np.trunc(stored)).all()):
            return stored.astype(np.int64)
    raise ValueError("TARGETID_DATA cannot be represented losslessly as signed integers")


def audit(cap_index, path, data):
    ids = data["id"]
    aggregates = {k: dict.fromkeys(COUNTS, 0) for k in ("all", "overlap")}
    seen = {k: np.zeros(len(ids), dtype=bool) for k in aggregates}
    sample_rows = []
    transfer = np.zeros((2, 4), dtype=np.int64)
    weighted_transfer = np.zeros((2, 4), dtype=np.float64)
    original_sums = np.zeros(2)
    perturbed_sums = np.zeros(2)
    with fits.open(path, memmap=True) as hdu:
        rows = hdu[1].data
        selected = np.random.default_rng(210087 + cap_index).choice(len(rows), 257, replace=False)
        for start in range(0, len(rows), CHUNK):
            batch = rows[start:start + CHUNK]
            stored = np.asarray(batch["TARGETID_DATA"])
            named = donor_keys(stored)
            index = np.searchsorted(ids, named)
            in_range = index < len(ids)
            index = np.minimum(index, len(ids) - 1)
            found = in_range & (ids[index] == named)
            z = batch["Z"]
            weight = batch["WEIGHT"].astype(np.float64)
            fkp = batch["WEIGHT_FKP"].astype(np.float64)
            donor_weight = data["WEIGHT"][index].astype(np.float64)
            donor_fkp = data["WEIGHT_FKP"][index].astype(np.float64)
            overlap = (z > 0.8) & (z < 1.1)
            opposite_lat = np.zeros(len(named), dtype=bool)
            if overlap.any():
                receiver_high = latitude_side(batch[overlap])
                overlap_donors = index[overlap]
                donor_high = data["high_lat"][overlap_donors]
                opposite_lat[overlap] = receiver_high != donor_high
                donor_region = 2 * data["cap"][overlap_donors] + donor_high
                cell = 4 * receiver_high.astype(np.uint8) + donor_region
                joined = found[overlap]
                combined_weight = weight[overlap] * fkp[overlap]
                assert np.isfinite(combined_weight).all() and (combined_weight >= 0).all()
                transfer += np.bincount(cell[joined], minlength=8).reshape(2, 4)
                weighted_transfer += np.bincount(
                    cell[joined], weights=combined_weight[joined], minlength=8
                ).reshape(2, 4)
                original_sums += np.bincount(receiver_high[joined], weights=combined_weight[joined], minlength=2)
                perturbed_weights = combined_weight * (1 + PERTURBATION * donor_high)
                perturbed_sums += np.bincount(receiver_high[joined], weights=perturbed_weights[joined], minlength=2)
            properties = {
                "random_rows": np.ones(len(batch), dtype=bool),
                "known_donor": found,
                "same_cap": found & (data["cap"][index] == cap_index),
                "same_photsys": found & (data["PHOTSYS"][index] == batch["PHOTSYS"]),
                "exact_z": found & (data["Z"][index] == z),
                "exact_weight": found & (donor_weight == weight),
                "exact_fkp": found & (donor_fkp == fkp),
                "exact_fkp_total": found & (donor_weight * donor_fkp == weight * fkp),
                "exact_z_wrong_donor": found & (data["Z"][(index + 1) % len(ids)] == z),
                "opposite_latitude_side": found & opposite_lat,
            }
            for key, scope in (("all", slice(None)), ("overlap", overlap)):
                for label, values in properties.items():
                    aggregates[key][label] += int(np.count_nonzero(values[scope]))
                seen[key][index[scope][found[scope]]] = True
            for offset in selected[(selected >= start) & (selected < start + len(batch))] - start:
                sample_rows.append(dict(index=int(start + offset), named=int(named[offset]),
                                        found=bool(found[offset]), exact_z=bool(properties["exact_z"][offset]),
                                        exact_weight=bool(properties["exact_weight"][offset]),
                                        exact_fkp=bool(properties["exact_fkp"][offset])))
    for scope, counts in aggregates.items():
        if scope == "all":
            counts.pop("opposite_latitude_side")
        counts["distinct_donors"] = int(seen[scope].sum())
        counts["repeat_assignments"] = counts["known_donor"] - counts["distinct_donors"]
    assert transfer.sum() == aggregates["overlap"]["known_donor"]
    assert transfer[:, (2 * cap_index, 2 * cap_index + 1)].sum() == aggregates["overlap"]["same_cap"]
    assert transfer[0, (1, 3)].sum() + transfer[1, (0, 2)].sum() == aggregates["overlap"]["opposite_latitude_side"]
    assert (weighted_transfer.sum(axis=1) > 0).all()
    fractions = weighted_transfer / weighted_transfer.sum(axis=1, keepdims=True)
    np.testing.assert_allclose(fractions @ np.ones(4), np.ones(2), rtol=0., atol=3e-16)
    high_fractions = fractions[:, (1, 3)].sum(axis=1)
    direct_slopes = (perturbed_sums - original_sums) / (PERTURBATION * original_sums)
    np.testing.assert_allclose(direct_slopes, high_fractions, rtol=0., atol=2e-11)
    return dict(counts=aggregates, sampled_rows=sample_rows, donor_counts=transfer.tolist(),
                donor_fkp_weight_sums=weighted_transfer.tolist(), donor_fkp_weight_fractions=fractions.tolist(),
                high_minus_low_receiver_share_contrast=float(high_fractions[1] - high_fractions[0]),
                fixed_assignment_finite_difference=dict(
                    relative_weight_step=PERTURBATION, baseline_sums=original_sums.tolist(),
                    perturbed_sums=perturbed_sums.tolist(), slopes=direct_slopes.tolist(),
                    max_absolute_slope_error=float(np.abs(direct_slopes - high_fractions).max())))


def run(root, manifest):
    hashes = bind(root, manifest)
    result = {}
    for tracer in TRACERS:
        donors = read_donors(root, tracer)
        result[tracer] = {
            cap: audit(i, root / filename(tracer, cap, True), donors)
            for i, cap in enumerate(CAPS)
        }
    return dict(realization="EZmock dark v1 FFA mock1", source_hashes=hashes, tracers=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = run(args.root.resolve(), args.manifest)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
