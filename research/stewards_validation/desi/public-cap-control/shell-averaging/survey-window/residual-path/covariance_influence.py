"""Measure local shell-quadrature sensitivity under joint DESI development weights."""
import json
import sys

from scipy.linalg import block_diag, cho_factor, cho_solve

from evaluate import HERE, grid_modes, model, np, run_mask

ESTIMATOR = HERE.parents[3] / "manifest-estimator"
sys.path.insert(0, str(ESTIMATOR))
from covariance_package import ORDER, load
from joint_gls import solve

SIDES = ("low", "high")
METHODS = ("averaged", "centered")


def fitted_data(bases, fit):
    return np.concatenate([
        model.predict(basis, fit[side]["b"], fit[side]["fnl"])
        for side, basis in zip(SIDES, bases)
    ])


def contrast(fit):
    return fit["high"]["fnl"] - fit["low"]["fnl"]


def native_influence(bases, fit, baseline, residual, factor):
    error = cho_solve(factor, fitted_data(bases, fit) - baseline)
    gradient, blocks, curvature = [], [], []
    start = 0
    for index, (side, basis) in enumerate(zip(SIDES, bases)):
        a, c, d, linear_b, linear_u, _ = basis
        b, fnl = fit[side]["b"], fit[side]["fnl"]
        u = fnl * (b - model.P)
        blocks.append(np.column_stack((2*b*a + u*c + linear_b, b*c + 2*u*d + linear_u)))
        e = error[start:start+a.size]
        curvature.append([[e @ (2*a), e @ c], [e @ c, e @ (2*d)]])
        gradient.extend((2*index - 1)*np.array([-fnl, 1.])/(b - model.P))
        start += a.size
    jacobian = block_diag(*blocks)
    weighted_jacobian = cho_solve(factor, jacobian)
    hessian = jacobian.T @ weighted_jacobian + block_diag(*curvature)
    assert np.linalg.eigvalsh(hessian)[0] > 0
    return residual * (weighted_jacobian @ np.linalg.solve(hessian, gradient))


def compare(bases, observed, covariance, labels, *, include_competing_minima=False):
    factor = cho_factor(covariance)
    fitted = {method: solve(tables, observed, covariance, include_competing_minima=include_competing_minima)
              for method, tables in bases.items()}
    baseline = fitted_data(bases["averaged"], fitted["averaged"])
    residual = observed - baseline
    terms, validation, shifts = {}, {}, {}
    for method, tables in bases.items():
        start = solve(tables, baseline, covariance)
        shifts[method] = {"noiseless": contrast(start), "measured": contrast(fitted[method])}
        terms[method] = native_influence(tables, start, baseline, residual, factor)
        delta = .001
        a, b = (contrast(solve(tables, baseline + sign*delta*residual, covariance))
                for sign in (1, -1))
        validation[method] = (a-b)/(2*delta)
        np.testing.assert_allclose(terms[method].sum(), validation[method], atol=.03, rtol=0)
    signed = terms["averaged"] - terms["centered"]
    output = {}
    for index, name in ((1, "cap"), (2, "multipole"), (3, "bin")):
        groups = [label.split(".")[index] for label in labels]
        output[name] = {group: float(signed[np.array(groups) == group].sum()) for group in dict.fromkeys(groups)}
    report = dict(contrasts=shifts, contributions=output, derivative=float(signed.sum()),
                effective_derivative_by_refit=validation,
                per_coordinate=dict(zip(labels, signed.tolist())))
    if include_competing_minima:
        report["competing_minima"] = {method: fit["competing_minima"] for method, fit in fitted.items()}
    return report


def main():
    prior = json.loads((HERE / "influence.json").read_text())
    archived = json.loads((HERE.parent / "measured.json").read_text())
    spectrum = model.ROOT / "fft-full.json"
    assert model.sha(spectrum) == archived["spectrum_sha256"]
    mock = json.loads(spectrum.read_text())
    assert mock["mock"] == 1
    fixture = ESTIMATOR / "synthetic-fixture"
    manifest = json.loads((fixture / "fit.json").read_text())
    covariance, _ = load(fixture, manifest["covariance"], manifest["realization"])
    modes = grid_modes(mock["boxsize"], mock["edges"])
    _, rate = model.background()
    powers, full = [], {method: [] for method in METHODS}
    for side in SIDES:
        basis = {}
        for cap in ("NGC", "SGC"):
            label = f"window-mock1-{cap}-{side}"
            verified = run_mask(label, modes, rate, basis)
            assert verified["archived_window_sha256"] == archived["windows"][label]
            band = mock["splits"][f"{cap}_{side}"]
            powers.extend((band["P0"], band["P2"]))
        for method in METHODS:
            full[method].append(np.concatenate([v[method] for v in basis.values()], axis=1))
    data = np.asarray(powers).ravel()
    rows = []
    for cut in (0, 1):
        keep = np.tile(np.arange(len(modes)) >= cut, 4)
        joint_keep = np.tile(keep, 2)
        bases = {method: [v[:, keep] for v in full[method]] for method in METHODS}
        labels = np.asarray(ORDER)[joint_keep]
        for name, cov in (("identity", 1e8*np.eye(len(data))), ("synthetic", covariance)):
            row = compare(bases, data[joint_keep], cov[np.ix_(joint_keep, joint_keep)], labels)
            if name == "identity":
                np.testing.assert_allclose(list(row["contributions"]["bin"].values()),
                                           prior[cut]["per_bin"], atol=.001, rtol=0)
            rows.append(dict(weighting=name, excluded=cut, **row))
    return dict(mock=1, covariance_sha256=manifest["covariance"]["sha256"], fits=rows)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, allow_nan=False))
