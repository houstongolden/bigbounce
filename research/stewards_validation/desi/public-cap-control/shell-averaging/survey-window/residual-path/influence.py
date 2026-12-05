"""Differentiate the measured-residual path using the exact local Hessian."""
import json

from evaluate import HERE, grid_modes, model, np, run_mask

METHODS = ("averaged", "centered")


def influence(operator, baseline, residual, fit):
    a, c, d, linear_b, linear_u, _ = operator
    b, fnl = fit["b"], fit["fnl"]
    u = fnl * (b - model.P)
    error = model.predict(operator, b, fnl) - baseline
    jacobian = np.column_stack((2*b*a + u*c + linear_b, b*c + 2*u*d + linear_u))
    hessian = jacobian.T @ jacobian + np.array([
        [error @ (2*a), error @ c],
        [error @ c, error @ (2*d)],
    ])
    assert np.linalg.eigvalsh(hessian)[0] > 0
    gradient = np.array([-fnl, 1.]) / (b - model.P)
    return (jacobian @ np.linalg.solve(hessian, gradient)) * residual


def main():
    reference = json.loads((HERE / "results.json").read_text())
    measured = json.loads((HERE.parent / "measured.json").read_text())
    spectrum = model.ROOT / "fft-full.json"
    assert model.sha(spectrum) == measured["spectrum_sha256"]
    mock = json.loads(spectrum.read_text())
    assert mock["mock"] == 1
    modes = grid_modes(mock["boxsize"], mock["edges"])
    _, rate = model.background()
    by_cut = {cut: {} for cut in (0, 1)}
    counts = len(modes)
    for side in ("high", "low"):
        basis, powers = {}, []
        for cap in ("NGC", "SGC"):
            label = f"window-mock1-{cap}-{side}"
            verified = run_mask(label, modes, rate, basis)
            assert verified["archived_window_sha256"] == measured["windows"][label]
            data = mock["splits"][f"{cap}_{side}"]
            powers.extend([data["P0"], data["P2"]])
        observed = np.asarray(powers).ravel()
        for cut, rows in by_cut.items():
            keep = np.tile(np.arange(counts) >= cut, 4)
            target = observed[keep]
            operators = {
                method: np.concatenate([values[method] for values in basis.values()], axis=1)[:, keep]
                for method in METHODS
            }
            fits = reference["fits"][side][str(cut)]["0.0"]
            average = fits["averaged"]
            baseline = model.predict(operators["averaged"], average["b"], average["fnl"])
            residual = target - baseline
            terms, checks = {}, {}
            for method, operator in operators.items():
                fit = fits[method]
                term = influence(operator, baseline, residual, fit)
                step = 0.001
                drop = np.ones(target.size, dtype=bool)
                repeat = model.fit(operator, baseline, drop)
                np.testing.assert_allclose(repeat["fnl"], fit["profile_fnl"], atol=.003, rtol=0)
                high = model.fit(operator, baseline + step*residual, drop)["fnl"]
                low = model.fit(operator, baseline - step*residual, drop)["fnl"]
                finite = (high - low) / (2*step)
                np.testing.assert_allclose(term.sum(), finite, atol=.01, rtol=0)
                terms[method] = term
                checks[method] = {"analytic": float(term.sum()), "refitted": finite}
            rows[side] = (terms["averaged"] - terms["centered"], checks)
    results = []
    for cut, rows in by_cut.items():
        contrast = (rows["high"][0] - rows["low"][0]).reshape(2, 2, counts-cut)
        endpoint = reference["contrast"][str(cut)]
        realized = endpoint["1.0"]["averaged_minus_centered"] - endpoint["0.0"]["averaged_minus_centered"]
        results.append({
            "bins_omitted": cut, "cap_order": ["NGC", "SGC"], "multipole_order": [0, 2],
            "per_cap_multipole_bin": contrast.tolist(), "per_bin": contrast.sum(axis=(0, 1)).tolist(),
            "per_cap": contrast.sum(axis=(1, 2)).tolist(), "per_multipole": contrast.sum(axis=(0, 2)).tolist(),
            "linearized_residual_shift": float(contrast.sum()), "realized_residual_shift": realized,
            "finite_difference_checks": {side: value[1] for side, value in rows.items()},
        })
    return results


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, allow_nan=False))
