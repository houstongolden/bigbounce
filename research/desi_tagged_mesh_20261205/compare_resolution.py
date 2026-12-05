"""Measure the paired 96³-to-128³ change on the pinned development sample."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from mpi4py import MPI
import numpy as np
from scipy.stats import t

from measure_mesh import (
    EDGES, NATIVE_SHA256, bind_inputs, bind_lrg, native, read_selection,
    sample_data, summarize,
)


SEED = 2026120505
SAMPLES = 128
PRIMARY_K_BOUNDS = (.018, .020)
QUADRUPOLE_INDEX = 1


def ordered_difference(first, second, spectra, mesh):
    orders = []
    for left, right, key in ((first, second, "qso_lrg"), (second, first, "lrg_qso")):
        results = []
        for a, b in zip(left, right, strict=True):
            power, k, counts = native(a[None, :], b[None, :], nmesh=mesh)
            np.testing.assert_array_equal(counts, spectra[key]["mode_counts"])
            np.testing.assert_allclose(k, spectra[key]["k"], rtol=1e-12)
            results.append(power)
        orders.append(np.array(results))
        print(f"Verified mesh {mesh}, order {key}", file=sys.stderr, flush=True)
    difference = orders[0] - orders[1]
    error = float(np.max(np.abs(difference[:, 0, :])))
    if error > 1e-9:
        raise ValueError(f"Monopole ordering symmetry failed at resolution {mesh}")
    return difference, error


def compare(args):
    if MPI.COMM_WORLD.size != 1:
        raise ValueError("Use exactly one MPI rank")
    raw = args.native_receipt.read_bytes()
    if hashlib.sha256(raw).hexdigest() != NATIVE_SHA256:
        raise ValueError("Native reference checksum differs")
    reference = json.loads(raw)
    previous = json.loads(args.confirmation.read_text())
    if (previous["native_receipt_sha256"], previous["seed"], previous["sample_per_region"]) != (
        NATIVE_SHA256, SEED, SAMPLES
    ):
        raise ValueError("Confirmation does not identify the frozen sample")
    _, qso_paths = bind_inputs(args.catalog_dir)
    _, lrg_paths = bind_lrg(args.catalog_dir, args.lrg_manifest)
    qso = read_selection(qso_paths["SGC"]["random"])["low"]
    lrg = read_selection(lrg_paths["SGC"]["random"])["low"]
    identity = reference["intake"]["SGC"]["low"]
    generator = np.random.default_rng(np.random.SeedSequence(SEED).spawn(1)[0])
    direction, a, b, weight, pair_count, unique = sample_data(qso, lrg, generator, identity, SAMPLES)
    first, second = direction * a[:, None], direction * b[:, None]
    spectra = reference["regions"]["SGC_low_96"]["spectra"]
    bin_edges = np.column_stack((EDGES[:-1], EDGES[1:]))
    matches = np.flatnonzero(np.all(np.isclose(bin_edges, PRIMARY_K_BOUNDS, rtol=0, atol=1e-12), axis=1))
    if matches.size != 1:
        raise ValueError("Cannot uniquely locate the registered primary bin")
    primary_bin = int(matches[0])
    peak = np.max(np.abs([spectra[key]["raw_real"] for key in ("qso_lrg", "lrg_qso")]), axis=(0, 2))
    scale = weight / peak
    low, error_low = ordered_difference(first, second, spectra, 96)
    old = previous["regions"]["SGC_low_96"]["mesh_ordering_difference"]
    current = summarize(low, scale)
    for key in ("mean_unit_pair", "mc_se_unit_pair"):
        np.testing.assert_allclose(current[key], old[key], rtol=1e-12, atol=1e-13)
    high, error_high = ordered_difference(first, second, spectra, 128)
    change = summarize(high - low, scale)
    value = 100 * change["mean_relative_to_native_peak"][QUADRUPOLE_INDEX][primary_bin]
    se = 100 * change["mc_se_relative_to_native_peak"][QUADRUPOLE_INDEX][primary_bin]
    half_width = float(t.ppf(.975, SAMPLES - 1) * se)
    return {
        "region": "SGC_low", "seed": SEED, "draws": SAMPLES, "unique_pairs": unique,
        "eligible_pairs": pair_count, "native_receipt_sha256": NATIVE_SHA256,
        "confirmation_sha256": hashlib.sha256(args.confirmation.read_bytes()).hexdigest(),
        "mode_counts": spectra["qso_lrg"]["mode_counts"], "k": spectra["qso_lrg"]["k"],
        "max_monopole_order_error": {"96": error_low, "128": error_high},
        "order_difference_96": current,
        "order_difference_128": summarize(high, scale),
        "paired_change": change,
        "primary": {
            "k_bounds": list(PRIMARY_K_BOUNDS), "contrast_percent_native_peak": value,
            "se_percentage_points": se, "approximate_95_percent_interval": [
                value - half_width, value + half_width],
            "interval_within_0_01_percentage_points": abs(value) + half_width <= .01,
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("catalog_dir", "lrg_manifest", "native_receipt", "confirmation", "output"):
        parser.add_argument(name, type=Path)
    inputs = parser.parse_args()
    inputs.output.write_text(json.dumps(compare(inputs), indent=2, allow_nan=False) + "\n")
