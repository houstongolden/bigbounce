"""Cross-check the witnessed gates without rerunning a paint."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path

import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("gates", type=Path)
    args = parser.parse_args()
    observed = json.loads(args.raw.read_text())
    reported = json.loads(args.gates.read_text())
    assert sha256(args.raw.read_bytes()).hexdigest() == reported["raw_sha256"]
    assert observed["seed"] == reported["seed"]
    assert observed["region"] == reported["footprint"] + "_high"
    values = np.array(observed["counts_minus_fkp_points"])
    q_time, lrg_time = observed["per_draw_seconds"]
    assert values.shape == (len(q_time), len(lrg_time), 9) == (48, 32, 9)
    assert all(math.isfinite(t) and t > 0 for t in q_time + lrg_time)

    def variance(cells):
        q, lrg, _ = cells.shape
        means_q = cells.mean(axis=1)
        means_lrg = cells.mean(axis=0)
        residual = cells - means_q[:, None, :] - means_lrg[None, :, :] + cells.mean(axis=(0, 1))
        interaction = (residual ** 2).sum(axis=(0, 1)) / ((q - 1) * (lrg - 1))
        return means_q.var(axis=0, ddof=1) / q + means_lrg.var(axis=0, ddof=1) / lrg - interaction / (q * lrg)

    original = variance(values[:32])
    challenger = variance(values[:, :24])
    assert np.isfinite(original).all() and np.isfinite(challenger).all()
    assert (original > 0).all() and (challenger > 0).all()
    ratio = np.sqrt(challenger / original)
    np.testing.assert_allclose(ratio, reported["all_se_ratios"], rtol=1e-12, atol=1e-14)
    budget_base = math.fsum(q_time[:32] + lrg_time)
    budget_challenger = math.fsum(q_time + lrg_time[:24])
    assert math.isclose(budget_base, reported["paint_seconds_balanced"], rel_tol=1e-13)
    assert math.isclose(budget_challenger, reported["paint_seconds_challenger"], rel_tol=1e-13)
    gates = {
        "first_shell": bool(ratio[0] <= .95),
        "all_shells": bool(ratio.max() <= 1.05),
        "paint_budget": budget_challenger <= budget_base,
    }
    assert gates == reported["gates"] and all(gates.values()) == reported["all_pass"]
    print(json.dumps({"agreement": True, "nine_shells": len(ratio), "per_draw_times_verified": 80, "gates": gates}))


if __name__ == "__main__":
    main()
