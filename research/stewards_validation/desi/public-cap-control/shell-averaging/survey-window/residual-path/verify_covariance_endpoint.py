"""Refit the measured endpoints with dense precision and derivative-free Powell."""
import json
import numpy as np
from scipy.linalg import solve
from scipy.optimize import minimize

from covariance_influence import ESTIMATOR, HERE, grid_modes, load, model, run_mask


def main():
    reference = json.loads((HERE / "covariance-influence.json").read_text())
    archived = json.loads((HERE.parent / "measured.json").read_text())
    spectrum = model.ROOT / "fft-full.json"
    assert model.sha(spectrum) == archived["spectrum_sha256"]
    mock = json.loads(spectrum.read_text())
    assert mock["mock"] == 1
    fixture = ESTIMATOR / "synthetic-fixture"
    doc = json.loads((fixture / "fit.json").read_text())
    cov, _ = load(fixture, doc["covariance"], doc["realization"])
    assert doc["covariance"]["sha256"] == reference["covariance_sha256"]

    modes = grid_modes(mock["boxsize"], mock["edges"])
    _, rate = model.background()
    bases, data = [], []
    for side in ("low", "high"):
        basis = {}
        for cap in ("NGC", "SGC"):
            name = f"window-mock1-{cap}-{side}"
            receipt = run_mask(name, modes, rate, basis)
            assert receipt["archived_window_sha256"] == archived["windows"][name]
            band = mock["splits"][f"{cap}_{side}"]
            data.extend((band["P0"], band["P2"]))
        bases.append({method: np.concatenate([v[method] for v in basis.values()], axis=1)
                      for method in ("averaged", "centered")})
    rows = []
    for cut in (0, 1):
        bandmask = np.tile(np.arange(len(modes)) >= cut, 4)
        mask = np.tile(bandmask, 2)
        power = np.asarray(data).ravel()[mask]
        precision = solve(cov[np.ix_(mask, mask)], np.eye(len(power)), assume_a="pos")
        ref = next(r for r in reference["fits"] if r["excluded"] == cut and r["weighting"] == "synthetic")
        for method in ("averaged", "centered"):
            operators = [table[method][:, bandmask] for table in bases]

            def objective(x):
                theory = np.concatenate([model.predict(op, x[2*i], 100*x[2*i+1])
                                         for i, op in enumerate(operators)])
                delta = theory - power
                return delta @ precision @ delta

            fits = [minimize(objective, seed, method="Powell", bounds=[(1, 5), (-10, 10)]*2,
                             options={"xtol": 1e-11, "ftol": 1e-13})
                    for seed in ([2, 0, 2, 0], [2, -1, 2, 1], [2, 1, 2, -1])]
            assert all(f.success for f in fits)
            best = min(fits, key=lambda f: f.fun)
            contrast = float(100*(best.x[3]-best.x[1]))
            expected = ref["contrasts"][method]["measured"]
            np.testing.assert_allclose(contrast, expected, atol=.0001, rtol=0)
            rows.append(dict(excluded=cut, quadrature=method, powellContrast=contrast,
                             difference=contrast-expected, chiSquared=float(best.fun)))
    return rows


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, allow_nan=False))
