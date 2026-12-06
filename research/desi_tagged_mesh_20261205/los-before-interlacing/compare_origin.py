"""Controlled mesh-origin shifts on already released DESI mock-1 draws."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from mpi4py import MPI
from pypower import CatalogFFTPower

from compare_resolution import FOLLOWUP_DRAWS, FOLLOWUP_SEED
from confirm_sgc_low import EDGES, NATIVE_SHA256, bind_inputs, bind_lrg
from confirm_sgc_low import native, read_selection, sample_data

PHASES = (("original", (0, 0, 0)), ("half_cell_x", (.5, 0, 0)),
          ("half_y_quarter_z", (0, .5, .25)), ("half_cell_diagonal", (.5, .5, .5)))
CONTROL = (1, -1, 1)
SAMPLE = 12
BOX = 9000


def evaluate(a, b, size, origin, interlacing=2):
    """The native unit pair and inert padding with only mesh center changed."""
    positions = [np.vstack((point, [13., 17., 19.])) for point in (a, b)]
    powers = CatalogFFTPower(
        data_positions1=positions[0], data_positions2=positions[1],
        data_weights1=np.array([1., 0.]), data_weights2=np.array([1., 0.]),
        wnorm=1., shotnoise_nonorm=0., position_type="pos",
        nmesh=size, boxsize=BOX, boxcenter=(BOX/size)*np.asarray(origin),
        edges=EDGES, ells=(0, 2), los="firstpoint", interlacing=interlacing, resampler="tsc",
    ).poles
    result = powers.get_power(remove_shotnoise=False, divide_wnorm=False)
    assert np.isfinite(result).all() and np.max(np.abs(result.imag)) < 1e-9
    return result.real, powers.k, powers.nmodes


def main(catalogue, output):
    assert MPI.COMM_WORLD.size == 1
    raw = (catalogue/"lrg-qso-native-results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == NATIVE_SHA256
    reference = json.loads(raw)
    identity = reference["intake"]["SGC"]["low"]
    spectrum = reference["regions"]["SGC_low_96"]["spectra"]
    np.testing.assert_allclose(EDGES[-2:], [.018, .020], atol=1e-15, rtol=0)
    _, qso = bind_inputs(catalogue)
    _, lrg = bind_lrg(catalogue, catalogue/"mock1-lrg-official.json")
    q = read_selection(qso["SGC"]["random"])["low"]
    l = read_selection(lrg["SGC"]["random"])["low"]
    rng = np.random.default_rng(np.random.SeedSequence(FOLLOWUP_SEED).spawn(1)[0])
    direction, ra, rb, weight, count, unique = sample_data(q, l, rng, identity, FOLLOWUP_DRAWS)
    xyz_a, xyz_b = direction[:SAMPLE]*ra[:SAMPLE, None], direction[:SAMPLE]*rb[:SAMPLE, None]
    assert np.max(np.abs([xyz_a, xyz_b])) < BOX/2-4*BOX/96
    peak = np.max(np.abs([row["raw_real"][1] for row in spectrum.values()]))
    scale = 100*weight/peak
    all_results, baseline = {}, {}
    controls = []
    parity_error = 0.0
    for origin_name, origin in PHASES:
        all_results[origin_name] = {}
        for mesh in (96, 128):
            rows = []
            for index, (a, b) in enumerate(zip(xyz_a, xyz_b, strict=True)):
                values = []
                for label, first, second in (("qso_lrg", a, b), ("lrg_qso", b, a)):
                    result, k, modes = evaluate(first, second, mesh, origin)
                    np.testing.assert_array_equal(modes, spectrum[label]["mode_counts"])
                    np.testing.assert_allclose(k, spectrum[label]["k"], rtol=1e-12)
                    if origin_name == "original" and index == 0:
                        forward = native(first[None,:], second[None,:], nmesh=mesh)[0]
                        np.testing.assert_array_equal(result, forward)
                    if origin_name == "original" and index < 2:
                        translated, kt, mt = evaluate(first, second, mesh, CONTROL)
                        np.testing.assert_array_equal(mt, modes)
                        np.testing.assert_allclose(kt, k, rtol=1e-12)
                        np.testing.assert_allclose(result[0], translated[0], atol=1e-9, rtol=0)
                        no_interlacing, _, _ = evaluate(first, second, mesh, origin, interlacing=0)
                        untranslated, _, _ = evaluate(first, second, mesh, CONTROL, interlacing=0)
                        np.testing.assert_allclose(no_interlacing, untranslated, atol=1e-9, rtol=0)
                        controls.append({
                            "prefix_draw_index": index, "grid": mesh, "order": label,
                            "interlaced_max_raw_monopole_error": float(np.max(abs((result-translated)[0]))),
                            "interlaced_max_raw_quadrupole_error": float(np.max(abs((result-translated)[1]))),
                            "interlaced_primary_raw_quadrupole_delta": float((translated-result)[1,-1]),
                            "uninterlaced_max_raw_quadrupole_error": float(np.max(abs((no_interlacing-untranslated)[1]))),
                        })
                    values.append(result)
                difference = values[0]-values[1]
                parity_error = max(parity_error, float(np.max(abs(difference[0]))))
                rows.append(float(difference[1,-1]*scale))
            all_results[origin_name][mesh] = np.array(rows)
            print(f"Measured {origin_name}, {mesh} cubed", flush=True)
    for origin_name, result in all_results.items():
        change = result[128]-result[96]
        if origin_name == "original":
            baseline = change
        delta = change-baseline
        all_results[origin_name] = {
            "pair_grid_change_percentage_points": change.tolist(),
            "mean_grid_change_percentage_points": float(change.mean()),
            "shift_from_original_percentage_points": float(delta.mean()),
            "shift_mc_se_percentage_points": float(delta.std(ddof=1)/np.sqrt(SAMPLE)),
            "rms_pairwise_shift_percentage_points": float(np.sqrt(np.mean(delta**2))),
        }
    assert parity_error < 1e-9
    payload = {
        "scope": "exploratory mesh-origin characterization following failed interlaced quadrupole whole-cell control",
        "seed": FOLLOWUP_SEED, "draws": SAMPLE, "parent_draws": FOLLOWUP_DRAWS,
        "eligible_pairs": count, "unique_parent_pairs": unique,
        "native_receipt_sha256": NATIVE_SHA256, "k_bounds": EDGES[-2:].tolist(),
        "whole_cell_controls": controls, "max_raw_monopole_reversal": parity_error,
        "original_whole_cell_control_passed": all(c["interlaced_max_raw_quadrupole_error"] < 1e-9 for c in controls),
        "normalization": "percentage points of fixed original 96-cubed native quadrupole peak",
        "phases": all_results,
    }
    with output.open("x") as file:
        json.dump(payload, file, indent=2, allow_nan=False)
        file.write("\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
