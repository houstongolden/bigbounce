"""Check the signal directions available to an exactly null-invariant scalar score."""
from itertools import product
import json

from gaussian_sign_stress import control_signal
from trace import B, block_diag, load_model, np, population_covariance, solve_triangular


def run():
    tables, _, _, windows = load_model()
    factor = np.linalg.cholesky(population_covariance())
    design = block_diag(*(table.T for table in tables))
    reference = control_signal(tables, B, B, 0, 0)

    def residual(low, high, shared, difference):
        contrast = control_signal(tables, low, high, shared - difference / 2, shared + difference / 2)
        return solve_triangular(factor, contrast - reference, lower=True)

    grid = list(product((B-.4, B, B+.4), (B-.4, B, B+.4), (-40, 0, 40)))
    null_space = np.column_stack([residual(low, high, common, 0) for low, high, common in grid])
    signal_space = solve_triangular(factor, design[:, [0, 1, 2, 3, 4, 6, 7, 8, 9, 10]], lower=True)
    relative_cut = 1e-10

    def basis(columns):
        norm = np.linalg.norm(columns, axis=0)
        active = norm > 1e-12
        u, s, _ = np.linalg.svd(columns[:, active] / norm[active], full_matrices=False)
        return u[:, s > s[0] * relative_cut], s

    fit, null_singular_values = basis(null_space)
    signal, _ = basis(signal_space)
    gap = np.linalg.norm(signal - fit @ (fit.T @ signal), ord=2)
    contrasts = np.column_stack([residual(low, high, shared, difference)
                                 for low, high, shared in grid for difference in (-40, 40)])
    leakage = np.linalg.norm(contrasts - fit @ (fit.T @ contrasts), axis=0) / np.linalg.norm(contrasts, axis=0)
    assert fit.shape[1] == signal.shape[1] == 10
    assert gap < 1e-9 and np.max(leakage) < 1e-9
    return {
        "window_sha256": windows, "null_grid_points": len(grid),
        "null_rank": fit.shape[1], "signal_rank": signal.shape[1],
        "relative_singular_cut": relative_cut, "null_singular_values": null_singular_values.tolist(),
        "operator_norm_signal_outside_null_span": float(gap),
        "largest_relative_endpoint_residual_outside_null_span": float(np.max(leakage)),
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
