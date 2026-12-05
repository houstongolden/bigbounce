"""Recover a known two-tracer spectrum through the discrete DESI masks."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from mpi4py import MPI
from pypower import CatalogMesh

from fft_closure import EDGES
from lrg_qso_native import fft_catalog
from paired_fits_intake import ROLES, bind_lrg, read_selection
from qso_overlap import bind_inputs

SIZE = 96
BOX = 9000.
DRAWS = 96
SEED = 20261205
RHO = .65
POWER = (10000., 6000.)
ORDERS = ("qso_lrg", "lrg_qso")
REGION = "NGC_low_96"
FFT_AXES = (0, 1, 2)
SHAPE = (SIZE,)*3


def forward(field):
    return np.fft.rfftn(field, axes=FFT_AXES)


def inverse(field):
    return np.fft.irfftn(field, s=SHAPE, axes=FFT_AXES)


def geometry(size=SIZE):
    f = np.fft.fftfreq(size)
    h = np.fft.rfftfreq(size)
    k = np.ix_(f*2*np.pi*size/BOX, f*2*np.pi*size/BOX, h*2*np.pi*size/BOX)
    radius = np.sqrt(sum(axis**2 for axis in k))
    bins = np.searchsorted(EDGES, radius, side="right")-1
    active = (bins >= 0) & (bins < len(EDGES)-1)
    half_weights = np.full(h.shape, 2)
    half_weights[[0, -1]] = 1
    multiplicity = np.broadcast_to(half_weights, radius.shape)[active]
    counts = np.bincount(bins[active], weights=multiplicity).astype(int)
    k_mean = np.bincount(bins[active], weights=radius[active]*multiplicity)/counts

    def shell(values):
        return np.bincount(bins[active], weights=values.real[active]*multiplicity)/counts

    x = np.ix_(*([np.arange(size)-size/2]*3))
    x_norm = np.sqrt(sum(axis**2 for axis in x))
    with np.errstate(divide="ignore", invalid="ignore"):
        ux = [np.where(x_norm > 0, axis/x_norm, 0.) for axis in x]
        uk = [np.where(radius > 0, axis/radius, 0.) for axis in k]
    angular = [(ux[i]*ux[j], uk[i]*uk[j]*(1 if i==j else 2))
               for i in range(3) for j in range(i,3)]
    compensated = np.prod(np.broadcast_arrays(*np.ix_(np.sinc(f),np.sinc(f),np.sinc(h))), axis=0)**-6
    return radius, compensated, x_norm > 0, angular, shell, counts, k_mean


def paint(files):
    chosen = {role: read_selection(files[role])["low"] for role in ROLES}
    data, data_weight, randoms, random_weight = fft_catalog(chosen)
    alpha = data_weight.sum()/random_weight.sum()
    mesh = CatalogMesh(data_positions=randoms, data_weights=alpha*random_weight, position_type="pos",
                       boxcenter=np.zeros(3), boxsize=BOX, nmesh=SIZE, resampler="tsc", interlacing=2)
    result = mesh.to_mesh().value.copy()
    np.testing.assert_allclose(result.sum(), data_weight.sum(), rtol=1e-13)
    return result


def predict_grid(first, second, xi, valid_los, angular, shell, norm):
    transformed_second = forward(second).conj()

    def response(first_weighted):
        correlation = inverse(forward(first_weighted)*transformed_second)
        return forward(xi*correlation)

    zero = response(first)
    weighted = sum(fourier_angles*response(first*position_angles) for position_angles,fourier_angles in angular)
    two = 2.5*(3*weighted-response(first*valid_los))
    return np.array([shell(zero), shell(two)])/norm


def measure_grid(first, second, valid_los, angular, shell, norm):
    transformed_second = forward(second).conj()
    weighted = sum(fourier_angles*forward(first*position_angles) for position_angles,fourier_angles in angular)
    two = 2.5*(3*weighted-forward(first*valid_los))
    return np.array([shell(forward(first)*transformed_second), shell(two*transformed_second)])/norm


def projected_scales(spectra, prediction):
    flat = prediction.ravel()
    return np.asarray(spectra).reshape(-1, flat.size) @ flat/(flat@flat)


def fit_scale(spectra, prediction):
    scores = projected_scales(spectra, prediction)
    return dict(mean=float(scores.mean()), standard_error=float(scores.std(ddof=1)/np.sqrt(len(scores))))


def run(root, manifest, native, windows):
    assert MPI.COMM_WORLD.size == 1
    _, qso_paths = bind_inputs(root)
    _, lrg_paths = bind_lrg(root, manifest)
    a,b = (paint(files["NGC"]) for files in (qso_paths, lrg_paths))
    radius, compensation, valid_los, angular, shell, counts, k = geometry()
    references = [native["regions"][REGION]["spectra"][name] for name in ORDERS]
    for ref in references:
        np.testing.assert_array_equal(counts, ref["mode_counts"])
        np.testing.assert_allclose(k, ref["k"], rtol=1e-13)
    norm = references[0]["normalization"]
    assert norm == references[1]["normalization"]

    edges = windows["input_edges"]
    p = np.zeros(radius.shape)
    for i,value in enumerate(POWER, start=1):
        p[(radius >= edges[i]) & (radius < edges[i+1])] = value
    # Unnormalized forward FFT: Var(FFT(delta)) = N_cells² P(k) / V.
    xi = inverse(RHO*p)*(SIZE/BOX)**3
    field_scale = np.sqrt(p*(SIZE/BOX)**3)
    compensated = (inverse(forward(a)*compensation), inverse(forward(b)*compensation))
    models = [predict_grid(first, second, xi, valid_los, angular, shell, norm)
              for first,second in ((a,compensated[1]),(b,compensated[0]))]

    records = []
    rng = np.random.default_rng(SEED)
    cross_amplitudes = np.r_[0, np.array(POWER)*RHO, 0, np.zeros(16)]
    archive_models = [(cross_amplitudes @ windows[f"{REGION}_{order}_matrix"]).reshape(2,-1)
                      for order in ORDERS]

    for draw in range(DRAWS):
        u,v = (forward(rng.standard_normal(SHAPE)) for _ in range(2))
        delta_q = inverse(u*field_scale)
        delta_l = inverse((RHO*u + np.sqrt(1-RHO**2)*v)*field_scale)
        series = [
            measure_grid(a*delta_q, compensated[1]*delta_l, valid_los, angular, shell, norm),
            measure_grid(b*delta_l, compensated[0]*delta_q, valid_los, angular, shell, norm),
        ]
        records.append(series)
        if (draw+1)%24 == 0:
            print(f"Measured {draw+1} paired sky injections",file=sys.stderr,flush=True)
    signals = np.array(records)
    results = {}
    for i, order in enumerate(ORDERS):
        grid_model, matched, swapped = models[i], archive_models[i], archive_models[1-i]
        phases = signals[:,i]
        fitted = fit_scale(phases,grid_model)
        assert abs(fitted["mean"]-1) < 4*fitted["standard_error"]
        computed = dict(grid_model=grid_model.tolist(), matched_window=matched.tolist(),
                        swapped_window=swapped.tolist(), mean=phases.mean(axis=0).tolist(),
                        mean_standard_error=(phases.std(axis=0,ddof=1)/np.sqrt(DRAWS)).tolist(),
                        fits=dict(grid=fitted, matched=fit_scale(phases,matched), swapped=fit_scale(phases,swapped)),
                        exact_grid_amplitude_if_fit_with=dict(
                            matched=float(projected_scales(grid_model,matched)[0]),
                            swapped=float(projected_scales(grid_model,swapped)[0])),
                        exact_grid_residual_rms=dict(
                            matched=np.sqrt(np.mean((grid_model-matched)**2,axis=1)).tolist(),
                            swapped=np.sqrt(np.mean((grid_model-swapped)**2,axis=1)).tolist()))
        results[order] = computed
    difference = signals[:,0]-signals[:,1]
    paired_theory = models[0]-models[1]
    paired_error = difference.std(axis=0,ddof=1)/np.sqrt(DRAWS)
    paired_max_z = np.max(np.abs(difference.mean(axis=0)-paired_theory)/paired_error,axis=1)
    np.testing.assert_allclose(paired_theory[0], 0., atol=1e-10)
    return dict(realization="mock1", region=REGION, draws=DRAWS, seed=SEED, field_correlation=RHO,
                injected_cross_top_hat_values=cross_amplitudes[:4].tolist(),
                k=k.tolist(), mode_counts=counts.tolist(), orders=results,
                paired_mean_difference=difference.mean(axis=0).tolist(),
                paired_difference_standard_error=paired_error.tolist(),
                paired_expected_difference=paired_theory.tolist(), paired_max_abs_z=paired_max_z.tolist())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("native_receipt", type=Path)
    parser.add_argument("windows", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with np.load(args.windows, allow_pickle=False) as windows:
        result = run(args.catalog_dir.resolve(), args.manifest, json.loads(args.native_receipt.read_text()), windows)
    result["window_archive_sha256"] = hashlib.sha256(args.windows.read_bytes()).hexdigest()
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
