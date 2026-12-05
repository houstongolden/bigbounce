"""Isolate released mock-1 tagged pairs in the native DESI FFT estimator."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from astropy.coordinates import SkyCoord
from mpi4py import MPI
import numpy as np
from pypower import CatalogFFTPower
from scipy.linalg import hadamard

from catalog_reduction import EDGES
from check import point_shells
from paired_fits_intake import CAPS, CHI, GRID, SIDES, bind_lrg, read_selection
from qso_overlap import bind_inputs
from radial_pairs import modes

SEED = 2026120503
SAMPLES = 16
NATIVE_SHA256 = "0e8eb54796d8ab7e47421a07480e7a0849e5d5d899599c1ba763aa5e78e6d57d"


def native(first, second, weights_first=None, weights_second=None, normalization=1., *, nmesh=96):
    # CatalogMesh requires two input rows even with an explicit box. An inert
    # row at a distinct location satisfies that check without changing paint.
    if len(first) == 1:
        first = np.vstack((first, [13., 17., 19.]))
        second = np.vstack((second, [13., 17., 19.]))
        weights_first = np.array([1. if weights_first is None else weights_first[0], 0.])
        weights_second = np.array([1. if weights_second is None else weights_second[0], 0.])
    poles = CatalogFFTPower(
        data_positions1=first, data_positions2=second,
        data_weights1=weights_first, data_weights2=weights_second,
        wnorm=normalization, shotnoise_nonorm=0., position_type="pos",
        nmesh=nmesh, boxsize=9000, boxcenter=np.zeros(3), edges=EDGES,
        ells=(0, 2), los="firstpoint", interlacing=2, resampler="tsc",
    ).poles
    power = poles.get_power(remove_shotnoise=False, divide_wnorm=False)
    if not np.isfinite(power).all() or np.max(np.abs(power.imag)) > 1e-9:
        raise ValueError("Expected finite real even multipoles")
    return power.real, poles.k, poles.nmodes


def check_controls(first, second, explicit):
    weights_a = np.array([.25, .75, 1.5, 2.5])
    weights_b = np.array([.5, 2., .125, 3.])
    codes = hadamard(4)
    answers = []
    for order, mesh_a, mesh_b, wa, wb in (
        (0, first, second, weights_a, weights_b),
        (1, second, first, weights_b, weights_a),
    ):
        terms = [native(mesh_a, mesh_b, signs*wa, signs*wb)[0] for signs in codes]
        expected = (explicit[order, :4] * (wa * wb)[:, None, None]).sum(axis=0)
        error = float(np.max(np.abs(np.mean(terms, axis=0) - expected)))
        if error > 1e-9:
            raise ValueError("Hadamard average did not isolate explicit matched terms")
        scaled = native(mesh_a[:1], mesh_b[:1], wa[:1], wb[:1], normalization=29.)[0]
        expected_scale = explicit[order, 0] * wa[0] * wb[0]
        scale_error = float(np.max(np.abs(scaled - expected_scale)))
        if scale_error > 1e-9:
            raise ValueError("Nonlinear raw scaling or fixed normalization failure")
        answers.append({"sign_code_error": error, "weight_and_wnorm_error": scale_error})
    return answers


def sample_data(qso, lrg, rng, identity, sample_size):
    _, left, right = np.intersect1d(qso.ids, lrg.ids, assume_unique=True, return_indices=True)
    a, b = qso.coordinates[left], lrg.coordinates[right]
    weights = qso.weights[left] * lrg.weights[right]
    if (len(left) != identity["random"]["same_angle_shifted_redshift"]
            or not np.array_equal(a[:, :2], b[:, :2])
            or (a[:, 2] == b[:, 2]).any() or (weights < 0.).any()
            or not np.isfinite(weights).all() or weights.sum() <= 0):
        raise ValueError("Input pair metadata differs from native receipt")
    np.testing.assert_allclose(weights.sum(), identity["random"]["weight_product_shifted_redshift"], rtol=1e-13)
    sample = rng.choice(len(left), sample_size, p=weights / weights.sum(), replace=True)
    angles = SkyCoord(a[sample, 0], a[sample, 1], unit="deg").cartesian.xyz.value.T
    radius_a, radius_b = [np.interp(c[sample, 2], GRID, CHI) for c in (a, b)]
    # Multiplying the unit-pair expectation by sum of weights restores the full total.
    factor = float(weights.sum() * np.prod(identity["alpha"]))
    return angles, radius_a, radius_b, factor, len(left), len(np.unique(sample))


def summarize(values, scale):
    mean = values.mean(axis=0)
    errors = values.std(axis=0, ddof=1) / np.sqrt(len(values))
    return {"mean_unit_pair": mean.tolist(), "mc_se_unit_pair": errors.tolist(),
            "mean_relative_to_native_peak": (mean * scale[:, None]).tolist(),
            "mc_se_relative_to_native_peak": (errors * scale[:, None]).tolist(),
            "max_absolute_mean_relative_to_native_peak": (np.max(np.abs(mean), axis=1) * scale).tolist()}


def run(args):
    if MPI.COMM_WORLD.size != 1:
        raise ValueError("This verification uses one MPI rank")
    raw = args.native_receipt.read_bytes()
    if hashlib.sha256(raw).hexdigest() != NATIVE_SHA256:
        raise ValueError("Native normalization receipt differs")
    reference = json.loads(raw)
    _, qso_paths = bind_inputs(args.catalog_dir)
    _, lrg_paths = bind_lrg(args.catalog_dir, args.lrg_manifest)
    vectors, lengths, _, bins = modes()
    regions, closure = {}, None
    generators = iter(np.random.SeedSequence(args.seed).spawn(4))
    for cap in CAPS:
        if args.region != "all" and not args.region.startswith(cap + "_"):
            continue
        left = read_selection(qso_paths[cap]["random"])
        right = read_selection(lrg_paths[cap]["random"])
        for side in SIDES:
            label = f"{cap}_{side}_96"
            if args.region != "all" and args.region != f"{cap}_{side}":
                continue
            direction, a, b, weight_scale, pair_count, unique = sample_data(
                left[side], right[side], np.random.default_rng(next(generators)), reference["intake"][cap][side], args.sample)
            qso, lrg = direction * a[:, None], direction * b[:, None]
            point = point_shells(vectors, lengths, bins, direction, b-a).transpose(2, 0, 1)
            measured = []
            spectra = reference["regions"][label]["spectra"]
            for left_pos, right_pos, key in ((qso, lrg, "qso_lrg"), (lrg, qso, "lrg_qso")):
                output = []
                for i in range(args.sample):
                    power, kmodes, counts = native(left_pos[i:i+1], right_pos[i:i+1])
                    np.testing.assert_array_equal(counts, spectra[key]["mode_counts"])
                    np.testing.assert_allclose(kmodes, spectra[key]["k"], rtol=1e-12)
                    output.append(power)
                measured.append(output)
            mesh = np.array(measured)
            parity = float(np.max(np.abs(mesh[0, :, 0]-mesh[1, :, 0])))
            if parity > 1e-9:
                raise ValueError("Native monopole differs after reversing pair order")
            if closure is None:
                closure = check_controls(qso[:4], lrg[:4], mesh)
            peak = np.max(np.abs([spectra[key]["raw_real"] for key in ("qso_lrg", "lrg_qso")]), axis=(0, 2))
            scale = weight_scale / peak
            regions[label] = {"pairs_in_catalog": pair_count, "unique_pairs_in_sample": unique,
                              "zero_lag_scale_relative_to_native_peak": scale.tolist(),
                              "monopole_ordering_control_max_abs_error": parity,
                              "point_mean_unit_pair": point.mean(axis=0).tolist(),
                              "mesh_mean_unit_pair_by_order": mesh.mean(axis=1).tolist(),
                              "qso_lrg_mesh_minus_point": summarize(mesh[0]-point, scale),
                              "lrg_qso_mesh_minus_point": summarize(mesh[1]-point, scale),
                              "mesh_ordering_difference": summarize(mesh[0]-mesh[1], scale)}
            print(f"Verified {label}", file=sys.stderr, flush=True)
    return {"scope": "TSC and interlacing, 96 mesh, same-angle tagged mock-1 pair diagnostic",
            "native_receipt_sha256": NATIVE_SHA256, "sample_per_region": args.sample, "seed": args.seed,
            "signed_isolation_controls": closure, "regions": regions}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("catalog_dir", "lrg_manifest", "native_receipt", "output"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--sample", type=int, default=SAMPLES)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--region", default="all", choices=("all", *(f"{cap}_{side}" for cap in CAPS for side in SIDES)))
    args = parser.parse_args()
    if args.sample < 4 or args.seed < 0:
        parser.error("Expected at least four draws and a nonnegative seed")
    args.output.write_text(json.dumps(run(args), indent=2, allow_nan=False) + "\n")
