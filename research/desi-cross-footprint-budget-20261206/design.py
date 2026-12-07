"""Select a split under each development footprint's own painting-time budget."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import numpy as np


def components(bank):
    n, m, _ = bank.shape
    row = bank.mean(axis=1)
    column = bank.mean(axis=0)
    residual = bank - row[:, None, :] - column[None, :, :] + bank.mean(axis=(0, 1))
    interaction = (residual**2).sum(axis=(0, 1)) / ((n - 1) * (m - 1))
    return np.array([row.var(axis=0, ddof=1) - interaction / m,
                     column.var(axis=0, ddof=1) - interaction / n,
                     interaction])


def choose(sources):
    footprints = []
    digests = {}
    for label, path in sources:
        raw = path.read_bytes()
        payload = json.loads(raw)
        bank = np.array(payload["counts_minus_fkp_points"])
        if bank.shape != (39, 32, 9) or not np.isfinite(bank).all() or payload["region"] != label:
            raise ValueError("Unexpected design bank")
        costs = np.array([np.median(times) for times in payload["per_draw_seconds"]])
        if costs.shape != (2,) or not np.all(np.isfinite(costs) & (costs > 0)):
            raise ValueError("Invalid design costs")
        footprints.append((components(bank), costs))
        digests[label] = sha256(raw).hexdigest()

    def evaluate(n, m):
        ratios, time = [], []
        for coef, costs in footprints:
            def var(a, b):
                return np.array([1 / a, 1 / b, 1 / (a*b)]) @ coef
            ref = var(32, 32)
            result = var(n, m)
            if not np.all((ref > 0) & (result > 0)):
                return None
            ratios.append(np.sqrt(result / ref).tolist())
            time.append(float(costs @ [n, m] / (costs.sum()*32)))
        return {"allocation": [n, m], "ratios": ratios, "relative_paint_time": time,
                "worst_first_shell_ratio": max(row[0] for row in ratios),
                "worst_all_shell_ratio": max(max(row) for row in ratios),
                "worst_relative_paint_time": max(time)}

    viable = []
    for n, m in product(range(20, 49), repeat=2):
        row = evaluate(n, m)
        if row and row["worst_all_shell_ratio"] <= 1.05 and row["worst_relative_paint_time"] <= 1:
            viable.append(row)
    viable.sort(key=lambda row: (row["worst_first_shell_ratio"], row["worst_all_shell_ratio"],
                                 row["worst_relative_paint_time"], sum(row["allocation"]), row["allocation"][0]))
    return {
        "footprint_order": [label for label, _ in sources],
        "source_sha256": digests,
        "predicted_feasible_allocations": len(viable),
        "predicted_allocations_passing_first_shell": sum(row["worst_first_shell_ratio"] <= .95 for row in viable),
        "winner": viable[0],
        "old_allocation": evaluate(39, 25),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("north", type=Path)
    cli.add_argument("south", type=Path)
    args = cli.parse_args()
    print(json.dumps(choose([("NGC_high", args.north), ("SGC_high", args.south)]), indent=2, allow_nan=False))
