"""Build portable, order-matched native FFT windows on DESI development mock 1."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from mpi4py import MPI
import numpy as np
from pypower import CatalogFFTWindow
from pypower.fft_window import get_correlation_function_tophat_derivative

from fft_closure import measure
from lrg_qso_native import fft_catalog
from paired_fits_intake import ROLES, SIDES, bind_lrg, read_selection
from qso_overlap import bind_inputs

EDGES_IN = np.array([.0001, .006, .012, .024, .06])
PROJECTIONS = ((0, 0), (2, 0), (4, 0), (1, 1), (3, 1))
ORDERS = ("qso_lrg", "lrg_qso")
FLAT = np.array([[1., 1., 1., 1.], [0., 0., 0., 0.], [0., 0., 0., 0.],
                 [0., 0., 0., 0.], [0., 0., 0., 0.]])
MIXED = np.array([[1., 1.4, .8, .4], [.18, .33, .21, .1], [.03, .06, .04, .02],
                  [0., 0., 0., 0.], [0., 0., 0., 0.]])


class CenteredSurveyFFTWindow(CatalogFFTWindow):
    """Avoid an undefined inverse-radius weight at the empty observer cell."""

    origin_interlacing_leakage = 0.
    cached_projection = None

    def _get_q(self, ellout, mout, projin):
        # pypower multiplies the field in place by each input top hat.
        # Cache only the geometry for the current input projection and return a copy.
        projection = (projin.ell, projin.wa_order)
        if self.cached_projection != projection:
            self.cached_projection = projection
            self.geometry = {}
        key = (ellout, mout)
        if key not in self.geometry:
            self.geometry[key] = self._uncached_q(ellout, mout, projin)
        return self.geometry[key].copy()

    def _uncached_q(self, ellout, mout, projin):
        if not projin.wa_order:
            return super()._get_q(ellout, mout, projin)
        origin = self.xnorm == 0
        if not np.any(origin):
            return super()._get_q(ellout, mout, projin)
        if np.count_nonzero(origin) != 1:
            raise ValueError("Unexpected observer-cell geometry")
        field = self.rfield1.value
        saved = field[origin].copy()
        self.origin_interlacing_leakage = float(np.abs(saved).max()/np.abs(field).max())
        # Assignment support does not reach the observer. Interlacing leaves
        # a nonzero mesh amplitude there. Mask it only in this 1/r term.
        self.xnorm[origin] = 1.
        field[origin] = 0.
        try:
            return super()._get_q(ellout, mout, projin)
        finally:
            field[origin] = saved
            self.xnorm[origin] = 0.


def window(first, second, reference, edges=EDGES_IN, projections=PROJECTIONS):
    radius_guard = 2*np.sqrt(3)*max(reference.attrs["boxsize"]/reference.attrs["nmesh"])
    if min(np.linalg.norm(first[2], axis=1).min(), np.linalg.norm(second[2], axis=1).min()) <= radius_guard:
        raise ValueError("A random point can reach the observer cell")
    calc = CenteredSurveyFFTWindow(
        randoms_positions1=first[2], randoms_weights1=first[3],
        randoms_positions2=second[2], randoms_weights2=second[3],
        edgesin=edges, projsin=list(projections), power_ref=reference, position_type="pos",
        shotnoise_nonorm=0.,
    )
    return calc.poles, calc.origin_interlacing_leakage


def checked_reference(first, second, mesh, frozen):
    p = measure(first, second, mesh)
    np.testing.assert_array_equal(p.nmodes, frozen["mode_counts"])
    np.testing.assert_array_equal(p.k, frozen["k"])
    np.testing.assert_allclose(p.wnorm, frozen["normalization"], rtol=1e-12)
    expected = np.array(frozen["raw_real"]) + 1j*np.array(frozen["raw_imag"])
    raw = p.get_power(remove_shotnoise=False, divide_wnorm=False, complex=True)
    np.testing.assert_allclose(raw, expected, rtol=1e-11, atol=1e-11*np.max(np.abs(expected)))
    return p


def mix_check(first, second, reference, matrix):
    terms = get_correlation_function_tophat_derivative(EDGES_IN, ell=0)

    def combined(s):
        return sum(weight*kernel(s) for weight, kernel in zip(MIXED[0], terms))

    control, _ = window(first, second, reference, [combined], [(0, 0)])
    direct = control.value[0].reshape(2, -1)
    composed = (MIXED[0] @ matrix.value[:len(terms)]).reshape(direct.shape)
    relative = np.max(np.abs(direct-composed), axis=1)/np.max(np.abs(direct), axis=1)
    assert np.all(relative < 1e-9)
    return relative.tolist()


def difference(a, b, method):
    a_level, b_level = method(a), method(b)
    return float(method(a-b)/max(a_level, b_level))


def run(directory, manifest_file, frozen):
    assert MPI.COMM_WORLD.size == 1
    _, qso_files = bind_inputs(directory)
    _, lrg_files = bind_lrg(directory, manifest_file)
    records, arrays = {}, {}
    for cap in qso_files:
        qso = {role: read_selection(qso_files[cap][role]) for role in ROLES}
        lrg = {role: read_selection(lrg_files[cap][role]) for role in ROLES}
        for side in SIDES:
            first = fft_catalog({role: qso[role][side] for role in ROLES})
            second = fft_catalog({role: lrg[role][side] for role in ROLES})
            for mesh in ((96, 128) if (cap, side) == ("NGC", "low") else (96,)):
                key = f"{cap}_{side}_{mesh}"
                matrices = []
                results = {}
                for order, left, right in zip(ORDERS, (first, second), (second, first)):
                    reference = checked_reference(left, right, mesh, frozen["regions"][key]["spectra"][order])
                    matrix, leakage = window(left, right, reference)
                    assert np.isfinite(matrix.value).all()
                    for axis, counts in zip(matrix.xout, matrix.weightsout):
                        np.testing.assert_array_equal(axis, reference.k)
                        np.testing.assert_array_equal(counts, reference.nmodes)
                    expected_weight = reference.wnorm*(left[3].sum()/left[1].sum())*(right[3].sum()/right[1].sum())
                    np.testing.assert_allclose(matrix.wnorm, expected_weight, rtol=2e-12)
                    np.testing.assert_allclose(matrix.wnorm_ref, reference.wnorm, rtol=2e-12)
                    matrices.append(matrix.value)
                    arrays[f"{key}_{order}_matrix"] = matrix.value
                    arrays[f"{key}_{order}_kout"] = np.stack(matrix.xout)
                    arrays[f"{key}_{order}_nx"] = np.stack(matrix.weightsout)
                    results[order] = dict(
                        normalization=float(matrix.wnorm), reference_normalization=float(reference.wnorm),
                        observer_cell_amplitude_relative_to_mesh_peak=leakage,
                        prediction_flat=(FLAT.ravel() @ matrix.value).reshape(2, -1).tolist(),
                        prediction_mixed=(MIXED.ravel() @ matrix.value).reshape(2, -1).tolist(),
                    )
                    if key == "NGC_low_96" and order == "qso_lrg":
                        results[order]["combined_monopole_relative_error"] = mix_check(left, right, reference, matrix)
                    print(f"Verified {key} {order}", file=sys.stderr, flush=True)
                ab, ba = (m.reshape(m.shape[0], 2, -1) for m in matrices)
                output_gaps = [difference(ab[:, i], ba[:, i], np.linalg.norm) for i in range(2)]
                order_gaps = {}
                for probe in ("flat", "mixed"):
                    left, right = (np.array(results[order][f"prediction_{probe}"]) for order in ORDERS)
                    order_gaps[probe] = [difference(a, b, lambda values: np.max(np.abs(values)))
                                         for a, b in zip(left, right)]
                records[key] = dict(matrix_output_frobenius_relative_gap=output_gaps,
                                    probe_output_peak_relative_gap=order_gaps, orders=results)
    return records, arrays


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("native", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    native = args.native.read_bytes()
    records, arrays = run(args.catalog_dir.resolve(), args.manifest, json.loads(native))
    compressed = args.output.with_suffix(".npz")
    np.savez_compressed(compressed, input_edges=EDGES_IN, input_projections=PROJECTIONS,
                        output_multipoles=[0, 2], **arrays)
    receipt = dict(realization="mock1", native_receipt_sha256=hashlib.sha256(native).hexdigest(),
                   archive_sha256=hashlib.sha256(compressed.read_bytes()).hexdigest(), regions=records)
    args.output.write_text(json.dumps(receipt, indent=2, allow_nan=False)+"\n")
