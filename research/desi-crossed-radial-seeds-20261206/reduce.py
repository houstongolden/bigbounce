"""Reduce crossed random seeds while respecting the two independent axes."""
import argparse
import json
from pathlib import Path

import numpy as np

BOOTSTRAP = 4096
BOOTSTRAP_SEED = 2026120606


def reduce(data):
    values = np.asarray(data["crossed_percent_native_peak"], dtype=float)
    assert np.isfinite(values).all()
    terms, n, m, shells = values.shape
    assert (n, m) == (16, 16) and shells == 9 and terms == 4
    np.testing.assert_allclose(values[3], values[:3].sum(axis=0), atol=1e-9, rtol=0)
    grand = values.mean(axis=(1, 2))
    row = values.mean(axis=2)
    col = values.mean(axis=1)
    residual = values - row[:, :, None, :] - col[:, None, :, :] + grand[:, None, None, :]
    residual_var = np.sum(residual**2, axis=(1, 2)) / ((n-1)*(m-1))
    components = np.stack([(row.var(axis=1, ddof=1)-residual_var/m)/n,
                           (col.var(axis=1, ddof=1)-residual_var/n)/m,
                           residual_var/(n*m)])
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    qso_count = rng.multinomial(n, np.full(n, 1/n), size=BOOTSTRAP)
    lrg_count = rng.multinomial(m, np.full(m, 1/m), size=BOOTSTRAP)
    replicates = np.einsum("bi,tijs,bj->bts", qso_count/n, values, lrg_count/m, optimize=True)
    diagonal = values[:, np.arange(n), np.arange(m), :]
    blocks = [values[:, lo:hi, lo:hi].mean(axis=(1,2)) for lo,hi in ((0,n//2),(n//2,n))]
    return {
        "region": data["region"], "k_h_mpc": data["k_h_mpc"], "terms": data["terms"],
        "mc_replicates": BOOTSTRAP, "mc_seed": BOOTSTRAP_SEED, "draws_per_tracer": n,
        "crossed_mean": grand.tolist(),
        "conditional_bootstrap_se": replicates.std(axis=0, ddof=1).tolist(),
        "conditional_bootstrap_interval": np.quantile(replicates,[.025,.975],axis=0).tolist(),
        "first_eight_diagonal_mean": diagonal[:,:n//2].mean(axis=1).tolist(),
        "sixteen_diagonal_mean": diagonal.mean(axis=1).tolist(),
        "disjoint_blocks": [group.tolist() for group in blocks],
        "mean_variance_component_labels": ["QSO_draw","LRG_draw","interaction"],
        "mean_variance_components_signed": components.tolist(),
        "unresolved_negative_components": np.argwhere(components<0).tolist(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = reduce(json.loads(args.input.read_text()))
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
