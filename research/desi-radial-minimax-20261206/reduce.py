"""Reproduce the fixed allocation choice and reduce the fresh bank."""
import argparse
import json
from pathlib import Path

import numpy as np


def components(x):
    n, m, _ = x.shape
    row, col = x.mean(axis=1), x.mean(axis=0)
    residual = x - row[:, None] - col[None, :] + x.mean(axis=(0, 1))
    interaction = np.sum(residual**2, axis=(0, 1)) / ((n-1)*(m-1))
    return np.array([row.var(axis=0, ddof=1)-interaction/m,
                     col.var(axis=0, ddof=1)-interaction/n, interaction])


def mean_variance(field, n, m):
    result = (field / np.array([n, m, n*m])[:, None]).sum(axis=0)
    if not np.all(np.isfinite(result) & (result > 0)):
        raise ValueError("Ratio requires positive finite variance for every shell")
    return result


def bank(payload, dims):
    matrix = np.asarray(payload["counts_minus_fkp_points"], dtype=float)
    if matrix.shape != (*dims, 9) or not np.isfinite(matrix).all():
        raise ValueError("Unexpected crossed-bank shape or values")
    return matrix


def run(pilot, fresh):
    design = bank(pilot, (56, 32))
    x = bank(fresh, (39, 32))
    if fresh["k_h_mpc"] != pilot["k_h_mpc"] or fresh["region"] != pilot["region"]:
        raise ValueError("Pilot and fresh bank must match in sky region and shells")
    field = components(design)
    baseline = mean_variance(field, 32, 32)
    predictions = {n: np.sqrt(mean_variance(field, n, 64-n)/baseline) for n in range(32, 57)}
    chosen = min(predictions, key=lambda n: (predictions[n].max(), n))
    assert chosen == 39 and fresh["allocations"] == {"balanced": [32, 32], "minimax": [39, 25]}
    observed = {}
    for name, (n, m) in fresh["allocations"].items():
        rectangle = x[:n, :m, :]
        field = components(rectangle)
        observed[name] = {"draw_counts": [n, m], "mean": rectangle.mean(axis=(0, 1)).tolist(),
                          "se": np.sqrt(mean_variance(field, n, m)).tolist(),
                          "field_components_signed": field.tolist(),
                          "paint_seconds": sum(fresh["per_draw_seconds"][0][:n]) + sum(fresh["per_draw_seconds"][1][:m])}
    ratio = np.asarray(observed["minimax"]["se"])/observed["balanced"]["se"]
    return {"k_h_mpc": fresh["k_h_mpc"], "region": fresh["region"],
            "pilot_predictions": {n: ratios.tolist() for n, ratios in predictions.items()},
            "pilot_choice": [chosen, 64-chosen], "observed": observed, "fresh_se_ratios": ratio.tolist(),
            "fresh_limiting_shell_index": int(ratio.argmax()),
            "first_shell_pass": bool(ratio[0] <= .95), "maximum_shell_pass": bool(ratio.max() <= 1.05)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("design", "fresh", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    summary = run(json.loads(args.design.read_text()), json.loads(args.fresh.read_text()))
    args.output.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
