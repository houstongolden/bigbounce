"""Check the covariance diagnostic under nonuniform independent paint noise."""

import json
import runpy
from pathlib import Path

import numpy as np

scope = runpy.run_path(str(Path(__file__).with_name("pilot-diagnostics.py")))
estimate = scope["cross_batch_covariance"]
count, mocks = 200_000, 8
seed = 2026121345
rng = np.random.default_rng(seed)
df = mocks - 1
projection = np.eye(mocks) - np.ones((mocks, mocks)) / mocks
d1 = np.diag([.02]*4 + [.09]*4)
d2 = np.diag([.04]*4 + [.12]*4)
results = []
for tau in (0, .15, .30):
    truth = rng.normal(0, tau, (count, mocks, 1))
    noise = rng.normal(0, np.sqrt(np.column_stack((d1.diagonal(), d2.diagonal()))), (count, mocks, 2))
    estimate_draws = estimate(truth + noise)
    expected_variance = (
        2*tau**4*df + tau**2*np.trace(projection @ (d1+d2))
        + np.trace(projection @ d1 @ projection @ d2)
    ) / df**2
    mean = float(estimate_draws.mean())
    observed_sd = float(estimate_draws.std(ddof=1))
    predicted_sd = float(np.sqrt(expected_variance))
    assert abs(mean - tau**2) < 4 * predicted_sd / np.sqrt(count)
    assert abs(observed_sd / predicted_sd - 1) < .02
    results.append({
        "tau": tau, "target_tau_squared": tau**2, "mean": mean,
        "observed_sd": observed_sd, "predicted_sd": predicted_sd,
        "negative_fraction": float(np.mean(estimate_draws < 0)),
    })
print(json.dumps({"seed": seed, "draws_per_scenario": count, "results": results}, indent=2))
