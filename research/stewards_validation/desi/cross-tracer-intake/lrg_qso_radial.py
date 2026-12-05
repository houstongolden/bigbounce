"""Evaluate the continuum multipoles of released, tagged radial random pairs."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from paired_fits_intake import CHI, GRID, SIDES, bind_lrg, read_selection
from qso_overlap import bind_inputs
from radial_pairs import continuum, modes


def pairs(qso, lrg):
    _, left, right = np.intersect1d(qso.ids, lrg.ids, assume_unique=True, return_indices=True)
    a, b = qso.coordinates[left], lrg.coordinates[right]
    assert (a[:, :2] == b[:, :2]).all()
    assert (a[:, 2] != b[:, 2]).all()
    distance = np.abs(np.interp(a[:, 2], GRID, CHI) - np.interp(b[:, 2], GRID, CHI))
    weights = qso.weights[left] * lrg.weights[right]
    return distance, weights


def run(root, lrg_manifest, native):
    _, qso_paths = bind_inputs(root)
    _, lrg_paths = bind_lrg(root, lrg_manifest)
    _, lengths, length_squared, bins = modes()
    counts = np.bincount(bins)
    unique, first, multiplicity = np.unique(length_squared, return_index=True, return_counts=True)
    k_mean = np.bincount(bins, lengths)/counts
    k_unique, bins_unique = lengths[first], bins[first]
    readings = {}
    for cap in qso_paths:
        first_sample = read_selection(qso_paths[cap]["random"])
        second_sample = read_selection(lrg_paths[cap]["random"])
        for side in SIDES:
            label = f"{cap}_{side}_96"
            distance, weights = pairs(first_sample[side], second_sample[side])
            identity = native["intake"][cap][side]
            assert len(distance) == identity["random"]["same_angle_shifted_redshift"]
            np.testing.assert_allclose(weights.sum(), identity["random"]["weight_product_shifted_redshift"], rtol=1e-13)
            alpha_product = float(np.prod(identity["alpha"]))
            total_pair_numerator = float(weights.sum()*alpha_product)
            normalized = weights/weights.sum()
            rounded = np.round(distance*10).astype(np.int64)
            hist = np.bincount(rounded, normalized)
            occupied = np.flatnonzero(hist)
            radii, probabilities = occupied/10, hist[occupied]
            at_mean = continuum(k_mean, distance, normalized)
            binned_at_mean = continuum(k_mean, radii, probabilities)
            max_diff = np.max(np.abs(at_mean-binned_at_mean), axis=0)
            np.testing.assert_array_less(max_diff, [.001, .005])
            bessel = continuum(k_unique, radii, probabilities)
            fraction = np.column_stack([
                np.bincount(bins_unique, bessel[:, ell]*multiplicity, minlength=len(counts))/counts
                for ell in range(2)
            ]).T
            diagnostic = total_pair_numerator*fraction
            spectra = native["regions"][label]["spectra"]
            for order in ("qso_lrg", "lrg_qso"):
                np.testing.assert_array_equal(2*counts, spectra[order]["mode_counts"])
                np.testing.assert_allclose(k_mean, spectra[order]["k"], rtol=1e-12)
            peak = np.max(np.abs([spectra[key]["raw_real"] for key in ("qso_lrg", "lrg_qso")]),
                          axis=(0, 2))
            readings[label] = dict(
                pairs=len(distance), unscaled_pair_weight=float(weights.sum()),
                alpha_product=alpha_product, zero_lag_weight_scale=total_pair_numerator,
                rms_hinv_mpc=float(np.sqrt(normalized @ distance**2)),
                direct_histogram_max_error=max_diff.tolist(), ratio_to_zero_lag=fraction.tolist(),
                diagnostic_numerator=diagnostic.tolist(),
                peak_relative_to_native=(np.max(np.abs(diagnostic), axis=1)/peak).tolist(),
            )
    return dict(scope="tagged radial pairs, even-multipole continuum averaged over native lattice magnitudes",
                k=k_mean.tolist(), mode_counts=(2*counts).tolist(), regions=readings)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir", type=Path)
    parser.add_argument("lrg_manifest", type=Path)
    parser.add_argument("native_receipt", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    native_bytes = args.native_receipt.read_bytes()
    data = run(args.catalog_dir.resolve(), args.lrg_manifest, json.loads(native_bytes))
    data["native_receipt_sha256"] = hashlib.sha256(native_bytes).hexdigest()
    args.output.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n")
