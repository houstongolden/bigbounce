"""Remove group dependence while keeping measured angular weights and radial targets."""
import json
from pathlib import Path

import numpy as np

from coupling import fit_marginals
from radial_reference import inverse_cdf

report = json.loads(Path("result.json").read_text())
rng = np.random.default_rng(2026120616)
uniforms = rng.random(100_000)
control = {}
for cap, models in report["model"].items():
    control[cap] = []
    for model in models:
        rows = np.array([g["weighted_fraction"] for g in model["groups"] if g["weighted_fraction"] > 0])
        prior = np.outer(rows, model["fits"]["mock"]["target"])
        target_result = {}
        for arm, measured in model["fits"].items():
            target = np.array(measured["target"])
            fitted, receipt = fit_marginals(prior, rows, target)
            conditional = fitted / fitted.sum(axis=1)[:, None]
            max_mass_error = float(abs(conditional - target).max())
            assert max_mass_error < 1e-14
            baseline = inverse_cdf(target, uniforms)
            max_z_error = max(float(abs(inverse_cdf(curve, uniforms) - baseline).max()) for curve in conditional)
            assert max_z_error < 1e-13
            target_result[arm] = dict(max_cell_probability_error=max_mass_error,
                                      max_inverse_redshift_error=max_z_error, **receipt)
        control[cap].append(target_result)
Path("rank-one-control.json").write_text(json.dumps(control, indent=2, allow_nan=False) + "\n")
