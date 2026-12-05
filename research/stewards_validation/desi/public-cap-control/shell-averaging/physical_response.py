"""Measure isolated shell averaging error in the existing CAMB development model."""
import json
import sys
from pathlib import Path

import numpy as np

from reproduce import grid_modes

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "fit-dev"))
import matched_response as model


def shell(modes, rate):
    k, counts = np.unique(modes, return_counts=True)
    weights = counts / counts.sum()
    matrix = np.zeros((3*len(k), 2))
    matrix[:len(k), 0] = weights
    matrix[len(k):2*len(k), 1] = weights
    coefficients = model.forward_basis([k, k, k], matrix, rate)
    pk, transfer = model.physical_transfer(k, model.Z)
    common = (model.B-model.P)*2*1.686*np.average(pk/transfer, weights=weights)
    derivative = common * np.array([2*model.B + 2*rate/3, 4*rate/3])
    finite = (model.predict(coefficients, model.B, 1.) - model.predict(coefficients, model.B, -1.))/2
    np.testing.assert_allclose(derivative, finite, rtol=1e-11)
    return coefficients, derivative


def experiment(box, edges, rate):
    exact, centered, rows = [], [], []
    for i, modes in enumerate(grid_modes(box, edges)):
        a, da = shell(modes, rate)
        b, db = shell(np.array([modes.mean()]), rate)
        exact.append(a)
        centered.append(b)
        rows.append(dict(edges=edges[i:i+2].tolist(), derivative_P0_P2=da.tolist(),
                         center_fractional_bias_P0_P2=(db/da-1).tolist()))
    exact = np.stack(exact, axis=2).reshape(6, -1)
    centered = np.stack(centered, axis=2).reshape(6, -1)
    recovered = []
    for fnl in (-10., 0., 10.):
        target = model.predict(exact, model.B, fnl)
        for cut in (0, 1):
            keep = np.tile(np.arange(len(rows)) >= cut, 2)
            matched = model.fit(exact, target, keep)
            approx = model.fit(centered, target, keep)
            np.testing.assert_allclose([matched["b"], matched["fnl"]], [model.B, fnl], atol=1e-7, rtol=0)
            recovered.append(dict(input_fnl=fnl, dropped_low_bins=cut, exact=matched, mean_k=approx))
    return dict(shells=rows, recoveries=recovered)


if __name__ == "__main__":
    geom = json.loads((HERE/"result.json").read_text())
    edges = np.array([b["edges"][0] for b in geom["bins"]] + [geom["bins"][-1]["edges"][1]])
    _, rate = model.background()
    result = {k: experiment(geom[key], edges, rate) for k,key in
              (("release","release_box_tested"), ("development","development_box"))}
    result.update(camb_version=model.camb.__version__, redshift=model.Z, bias=model.B, p=model.P, growth_rate=rate)
    print(json.dumps(result, indent=2, allow_nan=False))
