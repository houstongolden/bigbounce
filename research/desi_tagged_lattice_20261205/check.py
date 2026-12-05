"""Check the angular continuum approximation for public tagged DESI random pairs."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.special import spherical_jn

from paired_fits_intake import CAPS, CHI, GRID, SIDES, bind_lrg, read_selection
from qso_overlap import bind_inputs
from radial_pairs import modes, lattice_pair_sum

SAMPLE = 4096
SEED = 2026120501


def continuum_per_pair(lengths, distances):
    unique, counts = np.unique(lengths, return_counts=True)
    phase = unique[:, None] * distances
    weights = counts / counts.sum()
    return np.stack((weights @ spherical_jn(0, phase),
                     -5 * (weights @ spherical_jn(2, phase))))


def point_shells(vectors, lengths, bins, directions, distances):
    rows = []
    for shell in range(int(bins.max()) + 1):
        mask = bins == shell
        k_vectors = vectors[mask]
        k_lengths = lengths[mask]
        summed = np.zeros((2, len(distances)))
        for start in range(0, len(k_lengths), 256):
            batch = slice(start, start + 256)
            dot = k_vectors[batch] @ directions.T
            phase = np.cos(dot * distances)
            mu = dot / k_lengths[batch, None]
            summed[0] += phase.sum(axis=0)
            summed[1] += (phase * (7.5 * mu**2 - 2.5)).sum(axis=0)
        rows.append(summed / len(k_lengths))
    return np.stack(rows, axis=1)


def fixture(vectors, lengths, bins, directions, distances):
    dirs = directions[:8]
    offsets = distances[:8]
    count = np.bincount(bins)
    measured = point_shells(vectors, lengths, bins, dirs, offsets)
    reverse = point_shells(vectors, lengths, bins, dirs, -offsets)
    np.testing.assert_array_equal(measured, reverse)
    zero = point_shells(vectors, lengths, bins, dirs, np.zeros(len(offsets)))
    np.testing.assert_allclose(zero[0], 1, rtol=0, atol=2e-15)
    np.testing.assert_allclose(zero[1], 0, rtol=0, atol=2e-15)
    position_a = 2000 * dirs
    position_b = (2000 + offsets[:, None]) * dirs
    expected = lattice_pair_sum(vectors, lengths, bins, count, position_a,
                                position_b, dirs, dirs, np.full(len(offsets), 1 / len(offsets)))
    np.testing.assert_allclose(measured.mean(axis=2).T, expected[:, :2], atol=1e-13)
    return float(np.max(np.abs(measured.mean(axis=2).T-expected[:, :2])))


def check_region(qso, lrg, random, identity, spectra, vector_data, sample_size):
    vectors, lengths, bins = vector_data
    _, left, right = np.intersect1d(qso.ids, lrg.ids, assume_unique=True, return_indices=True)
    a, b = qso.coordinates[left], lrg.coordinates[right]
    weight = qso.weights[left] * lrg.weights[right]
    total = weight.sum()
    if not (len(left) == identity["random"]["same_angle_shifted_redshift"]
            and (a[:, :2] == b[:, :2]).all() and (a[:, 2] != b[:, 2]).all()
            and np.isfinite(weight).all() and (weight >= 0).all() and total > 0):
        raise ValueError("Shared-pair identities or weights disagree with the native measurement")
    np.testing.assert_allclose(total, identity["random"]["weight_product_shifted_redshift"], rtol=1e-13)
    sample = random.choice(len(left), size=sample_size, replace=True, p=weight / total)
    ra, dec = np.deg2rad(a[sample, :2]).T
    dirs = np.column_stack((np.cos(ra)*np.cos(dec), np.sin(ra)*np.cos(dec), np.sin(dec)))
    distance = np.interp(b[sample, 2], GRID, CHI) - np.interp(a[sample, 2], GRID, CHI)
    lattice = point_shells(vectors, lengths, bins, dirs, distance)
    continuum = np.stack([continuum_per_pair(lengths[bins == shell], np.abs(distance))
                          for shell in range(lattice.shape[1])], axis=1)
    difference = lattice - continuum
    mean = difference.mean(axis=2)
    se = difference.std(axis=2, ddof=1) / np.sqrt(sample_size)
    simultaneous_half_width = np.array([4, 20]) * np.sqrt(np.log(2 * 72 / .05) / (2*sample_size))
    normalized_weight = float(total * np.prod(identity["alpha"]))
    peak = np.max(np.abs([spectra[key]["raw_real"] for key in ("qso_lrg", "lrg_qso")]), axis=(0, 2))
    scale = normalized_weight / peak
    return {
        "total_eligible_pairs": len(left),
        "unique_sampled_pairs": len(np.unique(sample)),
        "zero_lag_weight_over_native_peak": scale.tolist(),
        "point_lattice": lattice.mean(axis=2).tolist(),
        "paired_continuum": continuum.mean(axis=2).tolist(),
        "paired_difference": mean.tolist(),
        "monte_carlo_se": se.tolist(),
        "peak_fraction_abs_paired_difference": (np.max(np.abs(mean), axis=1) * scale).tolist(),
        "peak_fraction_simultaneous_upper_bound": (
            (np.max(np.abs(mean), axis=1) + simultaneous_half_width) * scale).tolist(),
        "simultaneous_half_width_normalized": simultaneous_half_width.tolist(),
        "fixture_disagreement_max": fixture(vectors, lengths, bins, dirs, distance),
    }


def run(args):
    _, qso_paths = bind_inputs(args.catalog_dir)
    _, lrg_paths = bind_lrg(args.catalog_dir, args.lrg_manifest)
    native_bytes = args.native_receipt.read_bytes()
    native = json.loads(native_bytes)
    vectors, lengths, _, bins = modes()
    shell_counts = np.bincount(bins)
    means = np.bincount(bins, lengths) / shell_counts
    regions = {}
    generators = iter(np.random.SeedSequence(args.seed).spawn(4))
    for cap in CAPS:
        qsos = read_selection(qso_paths[cap]["random"])
        lrgs = read_selection(lrg_paths[cap]["random"])
        for side in SIDES:
            spectra = native["regions"][f"{cap}_{side}_96"]["spectra"]
            for order in ("qso_lrg", "lrg_qso"):
                np.testing.assert_array_equal(2 * shell_counts, spectra[order]["mode_counts"])
                np.testing.assert_allclose(means, spectra[order]["k"], rtol=1e-12)
            regions[f"{cap}_{side}"] = check_region(
                qsos[side], lrgs[side], np.random.default_rng(next(generators)),
                native["intake"][cap][side], spectra, (vectors, lengths, bins), args.sample)
    bound = np.max([r["peak_fraction_simultaneous_upper_bound"] for r in regions.values()], axis=0)
    return {"scope": "point lattice minus angular continuum for tagged development mock-1 randoms",
            "sample_per_region": args.sample, "seed": args.seed, "mode_counts": (2*shell_counts).tolist(),
            "native_receipt_sha256": hashlib.sha256(native_bytes).hexdigest(),
            "regions": regions, "maximum_peak_fraction_upper_bound": bound.tolist(),
            "passes_below_one_percent": (bound < .01).tolist()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("catalog_dir", "lrg_manifest", "native_receipt", "output"):
        parser.add_argument(argument, type=Path)
    parser.add_argument("--sample", type=int, default=SAMPLE)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    if args.sample < 8 or args.seed < 0:
        parser.error("expected at least eight draws and a nonnegative seed")
    args.output.write_text(json.dumps(run(args), indent=2, allow_nan=False) + "\n")
