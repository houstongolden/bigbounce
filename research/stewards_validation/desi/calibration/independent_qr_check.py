"""Run with the fit-dev environment, OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1.

Prints JSON on stdout. Uses the archived input loader and forward predictor only;
the projection basis comes from finite differences of model predictions.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.linalg import cholesky, qr, solve_triangular

from compress_model import load_model
from matched_response import B, ROOT, predict


def run():
    tables, data, _, window_hashes = load_model()

    def model(parameters):
        return np.concatenate([
            predict(table, *parameters[2*i:2*i+2]) for i, table in enumerate(tables)
        ])

    reference = np.array([B, 0., B, 0.])
    baseline = model(reference)
    probes = [(2., -180.), (2., 220.), (3.3, 330.), (3.3, -260.), (4.1, 40.)]
    columns = []
    for half in (0, 1):
        for bias, fnl in probes:
            point = reference.copy()
            point[2*half:2*half+2] = bias, fnl
            columns.append(model(point) - baseline)
    design = np.column_stack(columns)
    size = len(data)
    indices = np.arange(size)
    sigma = np.linspace(8000., 16000., size)
    metrics = {
        "equal": np.eye(size) * 1e8,
        "correlated": (0.54 ** np.abs(np.subtract.outer(indices, indices))) * np.outer(sigma, sigma),
    }
    seed = 819371
    lower = [1.08, -780., 1.08, -780.]
    upper = [4.93, 780., 4.93, 780.]
    points = np.random.default_rng(seed).uniform(lower, upper, size=(1024, 4))
    results = {}
    for name, covariance in metrics.items():
        factor = cholesky(covariance, lower=True)
        whitened = solve_triangular(factor, design, lower=True)
        q, r, _ = qr(whitened / np.linalg.norm(whitened, axis=0), mode="economic", pivoting=True)
        rank = int(np.count_nonzero(np.abs(np.diag(r)) > 1e-10))
        assert rank == 10
        reference_residual = solve_triangular(factor, data - baseline, lower=True)
        projected_reference = q.T @ reference_residual
        max_abs = max_scaled = 0.
        for point in points:
            residual = solve_triangular(factor, data - model(point), lower=True)
            full = residual @ residual - reference_residual @ reference_residual
            projected = q.T @ residual
            compressed = projected @ projected - projected_reference @ projected_reference
            error = abs(compressed - full)
            max_abs = max(max_abs, error)
            max_scaled = max(max_scaled, error / max(1., abs(full)))
        assert max_scaled < 1e-11
        results[name] = dict(rank=rank, max_abs_delta_chi2_error=max_abs,
                             max_error_over_max_one_abs_delta_chi2=max_scaled)
    return dict(
        data="development mock 1", bandpowers=size,
        bandpower_sha256=hashlib.sha256((Path(ROOT) / "fft-full.json").read_bytes()).hexdigest(),
        window_hashes=window_hashes, seed=seed, points_per_metric=len(points),
        uniform_bounds=[lower, upper], reference=reference.tolist(), basis_probes=probes,
        covariance_definitions={"equal":"1e8 I", "correlated":"Cij=sigma_i sigma_j 0.54^abs(i-j); sigma=linspace(8000,16000,72) in loader order"},
        results=results,
        conditional_sd_inflation_percent={
            str(n): 100 * (np.sqrt(1 + (n-4)/(401-(n-4)-2)) - 1) for n in (10, 72)
        },
    )


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
