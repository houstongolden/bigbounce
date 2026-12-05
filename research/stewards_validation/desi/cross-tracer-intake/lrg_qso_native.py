"""Measure two ordered DESI LRG–QSO multipoles on the public development mock."""
import argparse
import json
from pathlib import Path
import sys

from astropy.coordinates import SkyCoord
from mpi4py import MPI
import numpy as np

from fft_closure import measure
from paired_fits_intake import CHI, GRID, ROLES, SIDES, audit_cap, bind_lrg, read_selection
from qso_overlap import bind_inputs


def fft_catalog(catalog):
    fields = []
    for role in ROLES:
        sample = catalog[role]
        coordinates = sample.coordinates
        sky = SkyCoord(coordinates[:, 0], coordinates[:, 1], unit="deg")
        positions = np.interp(coordinates[:, 2], GRID, CHI)[:, None]*sky.cartesian.xyz.value.T
        assert len(positions) and np.abs(positions).max() < 4500
        fields.extend((positions, sample.weights))
    return tuple(fields)


def measure_region(qso, lrg, white, mesh):
    ordered = {}
    for name, left, right in [
        ("qso_auto", qso, None), ("lrg_auto", lrg, None),
        ("qso_lrg", qso, lrg), ("lrg_qso", lrg, qso),
    ]:
        result = measure(left, right, mesh)
        raw = result.get_power(remove_shotnoise=False, divide_wnorm=False, complex=True)
        assert np.isfinite(raw).all() and np.all(result.nmodes > 0)
        assert np.isfinite(result.wnorm) and result.wnorm > 0
        norm = float(result.wnorm)
        noise = float(result.shotnoise_nonorm)
        correction = noise if right is None else white
        corrected = raw.copy()
        corrected[0] -= correction
        ordered[name] = dict(
            k=result.k.tolist(), mode_counts=result.nmodes.tolist(), normalization=norm,
            raw_real=raw.real.tolist(), raw_imag=raw.imag.tolist(), native_shotnoise_numerator=noise,
            coincident_white_term_subtracted=correction, corrected_real=(corrected.real/norm).tolist(),
        )
    ab, ba = ordered["qso_lrg"], ordered["lrg_qso"]
    for row in ordered.values():
        assert row["mode_counts"] == ab["mode_counts"] and row["k"] == ab["k"]
    raw_ab, raw_ba = (np.array(row["raw_real"])+1j*np.array(row["raw_imag"]) for row in (ab, ba))
    scale = max(np.abs(raw_ab[0]).max(), np.abs(raw_ba[0]).max())
    monopole_gap = float(np.abs(raw_ab[0]-raw_ba[0]).max()/scale)
    assert ab["native_shotnoise_numerator"] == ba["native_shotnoise_numerator"] == 0.
    assert monopole_gap < 1e-9
    return dict(spectra=ordered, monopole_ordering_relative_gap=monopole_gap,
                peak_raw_quadrupole_ordering_delta=float(np.abs(raw_ab[1]-raw_ba[1]).max()))


def run(root, lrg_manifest):
    if MPI.COMM_WORLD.size != 1:
        raise ValueError("The development check uses one MPI rank")
    qso_proof, qso_paths = bind_inputs(root)
    lrg_proof, lrg_paths = bind_lrg(root, lrg_manifest)
    runs = {}
    intake = {}
    for cap, qso_files in qso_paths.items():
        qso = {role: read_selection(qso_files[role]) for role in ROLES}
        lrg = {role: read_selection(lrg_paths[cap][role]) for role in ROLES}
        intake[cap] = audit_cap(qso, lrg, self_control=False)
        for side in SIDES:
            first = fft_catalog({role: qso[role][side] for role in ROLES})
            second = fft_catalog({role: lrg[role][side] for role in ROLES})
            white = intake[cap][side]["candidate_white_total_per_order"]
            for mesh in ((96, 128) if (cap, side) == ("NGC", "low") else (96,)):
                label = f"{cap}_{side}_{mesh}"
                runs[label] = measure_region(first, second, white, mesh)
                print(f"Verified {label}", file=sys.stderr, flush=True)
    return dict(realization="mock1", selection="FFA overlap 0.8<z<1.1; latitude split |b|=40 deg",
                qso_inputs=qso_proof["caps"], lrg_inputs=lrg_proof, intake=intake, regions=runs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir", type=Path)
    parser.add_argument("lrg_manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = run(args.catalog_dir.resolve(), args.lrg_manifest)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
