"""Verify native ordered cross-spectrum closure on checksum-pinned mock-1 QSO rows."""

import argparse
import json
from pathlib import Path
import sys

from mpi4py import MPI
from pypower import CatalogFFTPower
import numpy as np

from qso_overlap import bind_inputs
from catalog_reduction import EDGES, load_catalog


def measure(first, second, mesh):
    def inputs(sample, index):
        positions, weights, randoms, random_weights = sample
        return {f"data_positions{index}": positions, f"data_weights{index}": weights,
                f"randoms_positions{index}": randoms, f"randoms_weights{index}": random_weights}

    settings = inputs(first, 1)
    if second is not None:
        settings.update(inputs(second, 2))
    return CatalogFFTPower(
        **settings, position_type="pos", edges=EDGES, nmesh=mesh,
        boxsize=9000, boxcenter=np.zeros(3), interlacing=2, resampler="tsc",
        ells=(0, 2), los="firstpoint",
    ).poles


def check(split, mesh):
    positions, weights, randoms, random_weights = split
    a = (positions[::2].copy(), weights[::2].copy(), randoms, random_weights)
    b = (positions[1::2].copy(), weights[1::2].copy(), randoms, random_weights)
    np.testing.assert_allclose(a[1].sum() + b[1].sum(), weights.sum(), rtol=1e-14)
    pairs = {
        "full": (split, None), "aa": (a, None), "bb": (b, None), "ab": (a, b), "ba": (b, a),
    }
    spectra = {key: measure(left, right, mesh) for key, (left, right) in pairs.items()}
    full = spectra["full"]
    for poles in spectra.values():
        np.testing.assert_array_equal(poles.nmodes, full.nmodes)
        np.testing.assert_array_equal(poles.k, full.k)
        assert np.isfinite(poles.wnorm) and poles.wnorm > 0

    spectra_raw = {
        key: poles.get_power(remove_shotnoise=False, divide_wnorm=False)
        for key, poles in spectra.items()
    }
    assert np.all(full.nmodes > 0) and all(np.isfinite(power).all() for power in spectra_raw.values())
    parent = spectra_raw["full"]
    reconstructed = sum(spectra_raw[key] for key in ("aa", "bb", "ab", "ba"))
    ordered_delta = spectra_raw["ab"] - spectra_raw["ba"]
    scale = np.max(np.abs(parent), axis=1)
    residual = np.max(np.abs(parent - reconstructed), axis=1) / scale
    ordering = np.max(np.abs(ordered_delta), axis=1) / scale
    assert np.all(residual < 1e-9) and ordering[0] < 1e-9

    shot = {name: float(poles.shotnoise_nonorm) for name, poles in spectra.items()}
    assert shot["ab"] == shot["ba"] == 0
    alpha_a, alpha_b = a[1].sum() / random_weights.sum(), b[1].sum() / random_weights.sum()
    shared_random_noise = 2 * alpha_a * alpha_b * (random_weights @ random_weights)
    shot_gap = shot["full"] - shot["aa"] - shot["bb"]
    # Compare the reconstructed parent because the gap subtracts large terms.
    restored_shot = shot["aa"] + shot["bb"] + shared_random_noise
    np.testing.assert_allclose(shot["full"], restored_shot, rtol=1e-12, atol=0)
    corrected = reconstructed.copy()
    corrected[0] -= shot["aa"] + shot["bb"] + shared_random_noise
    target = full.get_power(remove_shotnoise=True, divide_wnorm=False)
    corrected_error = np.max(np.abs(target - corrected), axis=1) / scale
    assert np.all(corrected_error < 1e-9)
    return dict(mesh=mesh, data_counts=[len(a[0]), len(b[0])], random_count=len(randoms),
                k=full.k.tolist(), nmodes=full.nmodes.tolist(),
                relative_closure_error=residual.tolist(),
                relative_corrected_closure_error=corrected_error.tolist(),
                ordering_change_relative_to_parent=ordering.tolist(),
                ordered_cross_raw={name: spectra_raw[name].real.tolist() for name in ("ab", "ba")},
                raw_parent=parent.real.tolist(), shot_noise_numerators=shot,
                shot_noise_gap=shot_gap, predicted_shared_random_noise=float(shared_random_noise),
                window_normalizations={key: float(poles.wnorm) for key, poles in spectra.items()})


def run(directory):
    if MPI.COMM_WORLD.size != 1:
        raise ValueError("The pinned control expects one MPI rank")
    manifest, files = bind_inputs(directory)
    readings = {}
    for cap, paths in files.items():
        for side in ("low", "high"):
            split = (*load_catalog(paths["tracer"], side), *load_catalog(paths["random"], side))
            readings[f"{cap}_{side}_96"] = check(split, 96)
            print(f"Verified {cap} {side} at mesh 96", file=sys.stderr, flush=True)
            if (cap, side) == ("NGC", "low"):
                readings[f"{cap}_{side}_128"] = check(split, 128)
                print(f"Verified {cap} {side} at mesh 128", file=sys.stderr, flush=True)
    return dict(mock=manifest["realization"], input_digests=manifest["caps"], regions=readings)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.catalog_dir.resolve()), indent=2, allow_nan=False))
