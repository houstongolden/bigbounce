"""Check a paired variance impossibility witness and ideal-arithmetic painter bound."""
import argparse
import hashlib
import json
from math import exp, fsum, log1p, sqrt
from pathlib import Path
import sys

import numpy as np

RHO = .84
LEVEL = .05
S = .8939436768 / 1.05


def mixture_witness():
    shape = np.array([[1., RHO], [RHO, 1.]])
    scale = np.diag([S, 1.])
    alternate = scale @ shape @ scale
    eigen, vectors = np.linalg.eigh(shape)
    inverse_root = (vectors / np.sqrt(eigen)) @ vectors.T
    threshold = np.linalg.eigvalsh(inverse_root @ alternate @ inverse_root)[-1]
    null_scale = threshold * 1.05
    target = null_scale * shape
    cases = []
    for weight in (.01, .001, .0001):
        rare = (target - (1-weight)*alternate)/weight
        assert min(np.linalg.eigvalsh(rare)) > 0
        mixed = (1-weight)*alternate + weight*rare
        np.testing.assert_allclose(mixed, target, atol=1e-14, rtol=1e-14)
        actual_rho = mixed[0,1]/sqrt(mixed[0,0]*mixed[1,1])
        assert abs(actual_rho-RHO) < 1e-14
        kurtosis = 3*((1-weight)*alternate.diagonal()**2
                       + weight*rare.diagonal()**2)/mixed.diagonal()**2
        powers = {}
        for banks in (40,240,424):
            no_contamination = exp(banks*log1p(-weight))
            powers[str(banks)] = min(1.,LEVEL/no_contamination)
        cases.append(dict(contamination_probability=weight, rare_covariance=rare.tolist(),
                          null_covariance=mixed.tolist(), null_correlation=actual_rho,
                          null_marginal_kurtoses=kurtosis.tolist(), power_upper_bounds=powers))
    return dict(alternate_sd_ratio_relative_to_ceiling=S, known_correlation=RHO,
                level=LEVEL, alternate_covariance=alternate.tolist(), cases=cases)


def painter_envelope(bundle, catalog, report):
    painter = bundle/"painter"
    sys.path[:0] = [str(p) for p in (painter, painter/"radial", painter/"native")]
    import mesh_replay as mesh

    manifest = catalog/"mock1-lrg-official.json"
    _, qso = mesh.bind_inputs(catalog)
    _, lrg = mesh.bind_lrg(catalog, manifest)
    totals = [fsum(mesh.read_selection(paths["SGC"]["tracer"])["high"].weights)
              for paths in (qso,lrg)]
    assert all(np.isfinite(totals)) and min(totals) > 0
    compensation, shell, counts, k = mesh.monopole_geometry(96)
    baseline = json.loads((painter/"meshes.json").read_text())["regions"]["SGC_high"]["96"]
    np.testing.assert_array_equal(counts, baseline["mode_counts"])
    np.testing.assert_allclose(k, baseline["k"], atol=1e-14, rtol=0)
    peak = baseline["baseline_peak"]
    assert peak > 0
    peak_check = abs(max(map(abs,baseline["baseline_raw"])) - peak)
    assert peak_check / peak < 1e-9
    average_compensation = shell(compensation)
    magnitude = 800 * totals[0] * totals[1] * average_compensation / peak

    payload = report.read_bytes()
    assert hashlib.sha256(payload).hexdigest() == (
        "0919bd5ff66205b8183303a5aaf1688d323c153b0d928f0363d0a853d5f45370")
    result = json.loads(payload)
    assert (result["status"],result["completed_banks"],result["primary_shell"]) == (
        "verified_complete",40,9)
    banks = result["banks"]
    points = np.array([[bank["prefix_means"][key] for key in
                        ("challenger_48_24","reference_32_32")] for bank in banks])
    assert np.all(np.abs(points) <= magnitude)
    differences = np.diff(points.reshape(20,2,2,9),axis=1)[:,0]
    ceilings = np.array([.95]+[1.05]*8)
    weights = (differences[:,1,:]*ceilings)**2-differences[:,0,:]**2
    lower_envelope = 4*magnitude**2
    log_upper = np.maximum(weights,0).sum(axis=0)/lower_envelope
    return [
        dict(shell=int(i+1),sd_ceiling=float(ceilings[i]),
             average_compensation=float(average_compensation[i]),absolute_bank_bound_points=float(magnitude[i]),
             ideal_lower_weight_bound=float(-lower_envelope[i]),
             observed_max_abs_prefix_points=float(np.abs(points[:,:,i]).max()),
             retrospective_upper_log_capital_for_linear_bets=float(log_upper[i]))
        for i in range(9)
    ], totals


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path)
    p.add_argument("catalog",type=Path)
    p.add_argument("south_reduction",type=Path)
    a=p.parse_args()
    bounds, totals=painter_envelope(a.bundle,a.catalog,a.south_reduction)
    print(json.dumps(dict(witness=mixture_witness(),south_data_weight_totals=totals,
        exact_arithmetic_south_painter_bounds=bounds,alpha_05_log_e_threshold=float(-np.log(.05))),
        indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
