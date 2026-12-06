"""Profile a first-order model shift with a fixed Gaussian covariance."""
import json
from pathlib import Path
import sys

import numpy as np


def profile_bias(covariance, signal, nuisances, displacement):
    c, g, n, delta = (np.asarray(x, dtype=float) for x in (covariance, signal, nuisances, displacement))
    size = g.size
    if (not size or g.shape != (size,) or delta.shape != (size,) or
        c.shape != (size, size) or n.ndim != 2 or n.shape[0] != size or
        not all(np.all(np.isfinite(x)) for x in (c, g, n, delta))):
        raise ValueError("Inconsistent or nonfinite likelihood vectors")
    scale = np.max(abs(c))
    if not scale or np.max(abs(c-c.T)) > 32 * np.finfo(float).eps * scale:
        raise ValueError("Covariance must be symmetric")
    l = np.linalg.cholesky((c+c.T)/2)
    z, d = np.linalg.solve(l, np.column_stack((g,delta))).T
    nuisance = np.linalg.solve(l,n)
    # Normalize nonzero columns before rank detection so nuisance units do not change the result.
    lengths = np.linalg.norm(nuisance, axis=0)
    nonzero = lengths > 0
    u,singular,_ = np.linalg.svd(nuisance[:, nonzero] / lengths[nonzero], full_matrices=False)
    threshold = max(nuisance.shape) * np.finfo(float).eps * (singular[0] if singular.size else 0)
    rank = np.count_nonzero(singular > threshold)
    q = u[:, :rank]
    gr = z - q @ (q.T @ z)
    dr = d - q @ (q.T @ d)
    norm = np.linalg.norm(gr)
    if norm <= 64 * np.finfo(float).eps * np.linalg.norm(z):
        raise ValueError("Target derivative is unidentifiable after nuisance projection")
    standardized = float((gr / norm) @ dr)
    return {
        "nuisance_rank": int(rank),
        "retained_target_information_fraction": (norm/np.linalg.norm(z))**2,
        "parameter_shift": standardized/norm,
        "parameter_sigma_fixed_covariance": 1/norm,
        "standardized_shift": standardized,
        "whitened_nuisance_residual_norm": float(np.linalg.norm(dr)),
    }


if __name__ == "__main__":
    args = json.loads(Path(sys.argv[1]).read_bytes())
    if set(args) != {"covariance", "signal", "nuisances", "displacement"}:
        raise ValueError("Expected covariance, signal, nuisances and displacement in the same ordered data basis")
    print(json.dumps(profile_bias(**args), indent=2, allow_nan=False))
