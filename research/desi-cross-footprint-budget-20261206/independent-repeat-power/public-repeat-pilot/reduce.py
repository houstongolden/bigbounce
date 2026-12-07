"""Reduce the fixed four-bank South pilot and its historical comparison."""
import argparse
import hashlib
import json
from pathlib import Path
import statistics
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from calculate import moments

SEEDS = tuple(range(2026121121, 2026121125))


def read(path):
    return json.loads(path.read_bytes())


def paint_seconds(raw):
    return sum(sum(axis) for axis in raw["per_draw_seconds"])


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sd(components, allocation):
    q, lrg = allocation
    a, b, interaction = components
    variance = a/q + b/lrg + interaction/(q*lrg)
    return [float(np.sqrt(v)) if np.isfinite(v) and v > 0 else None for v in variance]


def ratio(numerator, denominator):
    return [a/b if a is not None and b is not None else None for a, b in zip(numerator, denominator)]


def bank(raw):
    cells = np.asarray(raw["counts_minus_fkp_points"])
    assert cells.shape == (48, 32, 9) and np.isfinite(cells).all()
    x, y = (48, 24), (32, 32)
    challenger, reference = cells[:, :24], cells[:32, :]
    mc_x, mc_y, mc_all = moments(challenger), moments(reference), moments(cells)
    return {
        "seed": raw["seed"],
        "means": [challenger.mean(axis=(0,1)).tolist(), reference.mean(axis=(0,1)).tolist()],
        "estimated_sd_ratios": {
            "separate_prefix": ratio(sd(mc_x,x), sd(mc_y,y)),
            "shared_reference_only": ratio(sd(mc_y,x), sd(mc_y,y)),
            "shared_full_bank": ratio(sd(mc_all,x), sd(mc_all,y)),
        },
        "paint_seconds": paint_seconds(raw),
        "native_error": raw["native_error"],
        "closure_error": raw["closure_error"],
    }


def diagnostic(rows):
    x,y = np.array([[row["means"][0][8], row["means"][1][8]] for row in rows]).T
    c = 1.05
    u, v = x+c*y, c*y-x
    u, v = u-u.mean(), v-v.mean()
    products = u*v
    x_centered, y_centered = x-x.mean(), y-y.mean()
    np.testing.assert_allclose(products, c*c*y_centered**2 - x_centered**2, rtol=1e-10, atol=1e-20)
    influence = np.abs(products - products.mean())
    sample_rho = np.corrcoef(u,v)[0,1]
    return {
        "banks": len(rows),
        "challenger_to_reference_sd_ratio": float(x.std(ddof=1)/y.std(ddof=1)),
        "prefix_correlation": float(np.corrcoef(x,y)[0,1]),
        "gaussian_correlation_statistic": float(sample_rho*np.sqrt((len(rows)-2)/(1-sample_rho**2))),
        "studentized_covariance_statistic": float(np.sqrt(len(rows))*products.mean()/products.std(ddof=1)),
        "largest_share_absolute_centered_product": float(influence.max()/influence.sum()),
        "highest_leverage_seed": rows[int(influence.argmax())]["seed"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pilot", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    history, fresh = [], []
    seen = set()
    for trial in range(1, 8):
        for cap in ("NGC","SGC"):
            root = args.archive/f"trial-{trial:02d}"
            path = root/f"raw-{cap}.json"
            gate = read(root/f"{cap}-gates.json")
            assert digest(path) == gate["raw_sha256"] and gate["trial"] == trial
            raw = read(path)
            ids = set(sum(raw["fingerprints"], []))
            assert len(ids)==80 and not seen & ids
            seen |= ids
            if cap == "SGC":
                row = bank(raw)
                np.testing.assert_allclose(row["estimated_sd_ratios"]["separate_prefix"], gate["all_se_ratios"], rtol=2e-12)
                history.append(row)
    for seed in SEEDS:
        receipt = read(args.pilot/f"bank-{seed}.json")
        path = args.pilot/f"raw-{seed}.json"
        assert receipt["sha256"] == digest(path) and receipt["seed"] == seed
        raw = read(path)
        assert raw["region"] == "SGC_high" and raw["seed"] == seed
        assert max(raw["native_error"],raw["closure_error"]) < 1e-9
        ids = set(sum(raw["fingerprints"], []))
        assert len(ids)==80 and not seen & ids
        seen |= ids
        row = bank(raw)
        assert row["paint_seconds"] == receipt["paint_loop_seconds"] < receipt["wall_seconds"]
        fresh.append({**row,"sha256":receipt["sha256"],"wall_seconds":receipt["wall_seconds"]})
    pooled = history + fresh
    output = {
        "scope": "Public EZmock 1, high latitude South, one 96-cell mesh",
        "primary_shell": 9, "ceiling": 1.05,
        "new_distinct_draw_identifiers": 80*len(fresh),
        "fresh_banks": fresh,
        "fresh_shell_9": diagnostic(fresh),
        "exploratory_pooled_shell_9": diagnostic(pooled),
        "exploratory_leave_one_out": [
            {"omitted_seed":row["seed"], **diagnostic(pooled[:i]+pooled[i+1:])}
            for i,row in enumerate(pooled)
        ],
        "median_new_paint_loop_seconds": statistics.median(row["paint_seconds"] for row in fresh),
        "median_new_elapsed_seconds": statistics.median(row["wall_seconds"] for row in fresh),
        "median_historical_paint_loop_seconds": statistics.median(row["paint_seconds"] for row in history),
    }
    print(json.dumps(output,indent=2,allow_nan=False))


if __name__=="__main__":
    main()
