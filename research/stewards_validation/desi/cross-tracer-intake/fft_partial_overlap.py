"""Check DESI cross-spectrum shot-noise closure with partially shared randoms."""

import argparse
import json
from pathlib import Path
import sys

from astropy.io import fits
import numpy as np

from fft_closure import bind_inputs, load_catalog, measure


def common_random_rows(left, right):
    left_ids, left_positions, _ = left
    right_ids, right_positions, _ = right
    if left_ids.dtype.kind != "i" or right_ids.dtype.kind != "i":
        raise ValueError("Random identifiers must be signed integers")
    if len(np.unique(left_ids)) != len(left_ids) or len(np.unique(right_ids)) != len(right_ids):
        raise ValueError("Random identifiers must be unique within each input")
    _, i, j = np.intersect1d(left_ids, right_ids, assume_unique=True, return_indices=True)
    if not np.array_equal(left_positions[i], right_positions[j]):
        raise ValueError("A shared random identifier must have the same coordinates")
    return i, j


def check_identity_guards():
    positions = np.array([[1.0, 2.0, 3.0], [3.0, 4.0, 5.0]])
    weights = np.array([2.0, 3.0])
    left = (np.array([101, 102]), positions, weights)
    shuffled = (left[0][::-1], positions[::-1], weights[::-1])
    i, j = common_random_rows(left, shuffled)
    np.testing.assert_array_equal(i, [0, 1])
    np.testing.assert_array_equal(j, [1, 0])
    invalid = [
        ((left[0].astype(float), positions, weights), "signed integers"),
        ((np.array([101, 101]), positions, weights), "unique"),
        ((left[0], positions + 1, weights), "same coordinates"),
    ]
    for other, expected in invalid:
        try:
            common_random_rows(left, other)
        except ValueError as error:
            if expected in str(error):
                continue
            raise
        raise AssertionError(f"Invalid identifiers accepted: {expected}")


def raw(poles):
    return poles.get_power(remove_shotnoise=False, divide_wnorm=False)


def run_case(data_pos, data_weights, random_pos, random_weights, shared):
    ids = np.arange(len(random_weights))
    left_ids = ids[ids % 4 < 2]
    right_ids = ids[(ids % 4 == 2) | (ids % 4 == (1 if shared else 3))][::-1]
    left = (left_ids, random_pos[left_ids], random_weights[left_ids])
    right = (right_ids, random_pos[right_ids], random_weights[right_ids] * (0.8 + 0.1 * (right_ids % 5)))
    i, j = common_random_rows(left, right)
    expected_count = np.count_nonzero(ids % 4 == 1) if shared else 0
    assert len(i) == expected_count
    a = (data_pos[::2].copy(), data_weights[::2].copy(), left[1], left[2])
    b = (data_pos[1::2].copy(), data_weights[1::2].copy(), right[1], right[2])
    alpha_left = a[1].sum() / left[2].sum()
    alpha_right = b[1].sum() / right[2].sum()

    # Match the two field sums before normalization by combining common objects.
    combined_weights = np.zeros(len(ids), dtype=float)
    combined_weights[left_ids] += alpha_left * left[2]
    combined_weights[right_ids] += alpha_right * right[2]
    present = combined_weights > 0
    np.testing.assert_allclose(combined_weights.sum(), data_weights.sum(), rtol=1e-14)
    parent = (data_pos, data_weights, random_pos[present], combined_weights[present])
    pairs = {"parent": (parent, None), "aa": (a, None), "bb": (b, None), "ab": (a, b), "ba": (b, a)}
    spectra = {key: measure(first, second, 96) for key, (first, second) in pairs.items()}
    for poles in spectra.values():
        np.testing.assert_array_equal(poles.k, spectra["parent"].k)
        np.testing.assert_array_equal(poles.nmodes, spectra["parent"].nmodes)
        assert np.isfinite(poles.wnorm) and poles.wnorm > 0

    shot = {key: float(value.shotnoise_nonorm) for key, value in spectra.items()}
    assert shot["ab"] == shot["ba"] == 0
    projected_cross_shot = float(alpha_left * alpha_right * np.dot(left[2][i], right[2][j]))
    restored_shot = shot["aa"] + shot["bb"] + 2 * projected_cross_shot
    np.testing.assert_allclose(shot["parent"], restored_shot, rtol=1e-12, atol=0)
    parent_raw = raw(spectra["parent"])
    reconstructed = sum(raw(spectra[key]) for key in ("aa", "bb", "ab", "ba"))
    scale = np.max(np.abs(parent_raw), axis=1)
    raw_error = np.max(np.abs(reconstructed - parent_raw), axis=1) / scale
    target = spectra["parent"].get_power(remove_shotnoise=True, divide_wnorm=False)
    uncorrected = reconstructed.copy()
    uncorrected[0] -= shot["aa"] + shot["bb"]
    corrected = reconstructed.copy()
    corrected[0] -= restored_shot
    uncorrected_error = np.max(np.abs(uncorrected - target), axis=1) / scale
    corrected_error = np.max(np.abs(corrected - target), axis=1) / scale
    assert np.max(raw_error) < 1e-9 and np.max(corrected_error) < 1e-9
    return dict(
        counts=dict(random_a=len(left_ids), random_b=len(right_ids), shared=len(i),
                    merged=int(present.sum()), data_a=len(a[1]), data_b=len(b[1])),
        alpha=[float(alpha_left), float(alpha_right)],
        cross_noise_per_order=projected_cross_shot,
        parent_shot_noise_gap=float(shot["parent"] - shot["aa"] - shot["bb"]),
        combined_cross_noise_fraction_of_parent=2 * projected_cross_shot / shot["parent"],
        raw_closure_relative_to_parent=raw_error.tolist(),
        omitted_cross_noise_error_relative_to_parent=uncorrected_error.tolist(),
        corrected_closure_relative_to_parent=corrected_error.tolist(),
        window_normalizations={key: float(value.wnorm) for key, value in spectra.items()},
        k=spectra["parent"].k.tolist(), nmodes=spectra["parent"].nmodes.tolist(),
    )


def inspect_identity(path):
    """Describe released IDs without exposing individual identifiers."""
    with fits.open(path, memmap=True) as source:
        ids = np.asarray(source[1].data["TARGETID"])
        assigned = np.asarray(source[1].data["TARGETID_DATA"])
        integer_count = len(np.unique(ids))
        fp_count = len(np.unique(ids.astype(np.float64)))
        return dict(rows=len(ids), targetid_dtype=str(ids.dtype), unique_targetid=integer_count,
                    distinct_after_binary64_cast=fp_count, identifiers_collapsed=integer_count - fp_count,
                    distinct_targetid_data=len(np.unique(assigned)))


def run(directory):
    check_identity_guards()
    manifest, paths = bind_inputs(directory)
    identity = {cap: inspect_identity(files["random"]) for cap, files in paths.items()}
    data_pos, data_weights = load_catalog(paths["NGC"]["tracer"], "low")
    random_pos, random_weights = load_catalog(paths["NGC"]["random"], "low")
    args = data_pos, data_weights, random_pos, random_weights
    result = {}
    for label, shared in (("partial", True), ("disjoint", False)):
        result[label] = run_case(*args, shared=shared)
        print(f"Completed {label} overlap control", file=sys.stderr, flush=True)
    return dict(mock=manifest["realization"], inputs=manifest["caps"]["NGC"],
                region="NGC_low", mesh=96, released_random_identity=identity, cases=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.catalog_dir.resolve()), indent=2, allow_nan=False))
