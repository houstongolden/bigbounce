"""Compute frozen repeat-paint workload scenarios from archived public banks."""
import argparse
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.special import roots_legendre
from scipy.stats import chi2, nct, t

ALPHA = .05
CAPS = ("NGC", "SGC")
LIMIT = 16_384
JOINT_TARGET = 1 - .2 / 18


@lru_cache(maxsize=512)
def quadrature(n, nodes):
    abscissae, weights = roots_legendre(nodes)
    predictor_norm = np.sqrt(chi2.ppf((abscissae + 1) / 2, n - 1))
    return t.isf(ALPHA, n - 2), predictor_norm, weights / 2


def transformed_correlation(ratio, threshold, correlation):
    marginal = ratio**2 + threshold**2
    cross = 2 * ratio * threshold * correlation
    return (threshold**2 - ratio**2) / np.sqrt((marginal + cross) * (marginal - cross))


def power(n, correlation, nodes=256):
    critical, predictor_norm, weights = quadrature(n, nodes)
    noncentrality = predictor_norm * correlation / np.sqrt(1 - correlation**2)
    return float(weights @ nct.sf(critical, n - 2, noncentrality))


def count(correlation, target):
    if correlation <= 0 or power(LIMIT, correlation) < target:
        return None
    low, high = 3, LIMIT
    while low < high:
        midpoint = (low + high) // 2
        if power(midpoint, correlation) < target:
            low = midpoint + 1
        else:
            high = midpoint
    return low


def check_counts(correlation, counts):
    for target, n in zip((.8, JOINT_TARGET), counts):
        if n is None:
            assert correlation <= 0 or power(LIMIT, correlation, nodes=512) < target
            continue
        reached = power(n, correlation, nodes=512)
        assert abs(reached - power(n, correlation)) < 2e-6
        assert reached >= target
        if n > 3:
            assert power(n - 1, correlation, nodes=512) < target


def scenario(ratio, threshold, correlation):
    rho = transformed_correlation(ratio, threshold, correlation)
    result = [count(rho, target) for target in (.8, JOINT_TARGET)]
    check_counts(rho, result)
    return {
        "planning_sd_ratio": float(ratio),
        "ceiling": threshold,
        "prefix_correlation": float(correlation),
        "marginal_80_pairs": result[0],
        "joint_80_bound_pairs": result[1],
        "unreachable_reason": None if all(n is not None for n in result) else (
            "at_or_above_ceiling" if rho <= 0 else "search_limit"
        ),
    }


def moments(cells):
    n, m, _ = cells.shape
    row = cells.mean(axis=1)
    col = cells.mean(axis=0)
    interaction = cells - row[:, None] - col[None, :] + cells.mean(axis=(0, 1))
    c = np.sum(interaction**2, axis=(0, 1)) / ((n - 1) * (m - 1))
    return np.vstack((row.var(axis=0, ddof=1) - c/m, col.var(axis=0, ddof=1) - c/n, c))


def estimate(banks):
    a, b, c = np.mean(banks, axis=0)
    va = a/48 + b/24 + c/(48*24)
    vb = a/32 + b/32 + c/(32*32)
    covariance = a/48 + b/32 + c/(48*32)
    assert np.all((va > 0) & (vb > 0) & (np.abs(covariance) < np.sqrt(va*vb)))
    return np.sqrt(va/vb), covariance/np.sqrt(va*vb)


def load_pilot(root):
    banks = {cap: [] for cap in CAPS}
    timings = []
    fingerprints = set()
    inputs = []
    for trial in range(1, 8):
        seconds = 0
        for cap in CAPS:
            folder = root / f"trial-{trial:02d}"
            raw = (folder / f"raw-{cap}.json").read_bytes()
            gate = json.loads((folder / f"{cap}-gates.json").read_bytes())
            digest = sha256(raw).hexdigest()
            assert digest == gate["raw_sha256"] and gate["trial"] == trial
            data = json.loads(raw)
            assert data["region"] == f"{cap}_high" and data["seed"] == gate["seed"]
            assert data["native_error"] < 1e-9 and data["closure_error"] < 1e-9
            assert gate["disjoint_draws"]
            identifiers = set(sum(data["fingerprints"], []))
            assert len(identifiers) == 80 and not identifiers & fingerprints
            fingerprints |= identifiers
            cells = np.asarray(data["counts_minus_fkp_points"])
            assert cells.shape == (48, 32, 9) and np.isfinite(cells).all()
            qso, lrg = data["per_draw_seconds"]
            assert len(qso) == 48 and len(lrg) == 32 and min(qso + lrg) > 0
            seconds += sum(qso) + sum(lrg)
            banks[cap].append(moments(cells))
            inputs.append({"trial": trial, "footprint": cap, "sha256": digest})
        timings.append(seconds)
    return banks, timings, inputs


def footprint_cases(cap, moments_by_bank):
    ratios, correlations = estimate(moments_by_bank)
    return [
        {"footprint": cap, "shell": i, **scenario(ratio, .95 if i == 1 else 1.05, correlation)}
        for i, (ratio, correlation) in enumerate(zip(ratios, correlations), 1)
    ]


def bottleneck(rows, field):
    if any(row[field] is None for row in rows):
        return None
    return max(row[field] for row in rows)


def direct_simulation():
    rng = np.random.Generator(np.random.PCG64(2026121015))
    n = 35
    critical = t.isf(ALPHA, n-2)
    cases = ((.95, .95, .8), (.90, .95, .8), (1., .95, .8))
    results = []
    for ratio, threshold, correlation in cases:
        successes = 0
        batches, batch_size = 16, 8192
        for _ in range(batches):
            y = rng.standard_normal((batch_size, n))
            z = rng.standard_normal(y.shape)
            x = ratio * (correlation*y + np.sqrt(1-correlation**2)*z)
            s, d = x + threshold*y, threshold*y - x
            s -= s.mean(axis=1, keepdims=True)
            d -= d.mean(axis=1, keepdims=True)
            sample_rho = (s*d).sum(axis=1) / np.sqrt((s*s).sum(axis=1) * (d*d).sum(axis=1))
            statistic = sample_rho * np.sqrt((n-2)/(1-sample_rho**2))
            successes += int(np.sum(statistic > critical))
        replicates = batches * batch_size
        numerical = power(n, transformed_correlation(ratio, threshold, correlation))
        assert abs(successes / replicates - numerical) < 5 * np.sqrt(numerical*(1-numerical)/replicates)
        assert abs(numerical - ALPHA) < 1e-12 if ratio == threshold else (numerical > ALPHA) == (ratio < threshold)
        results.append({
            "repeat_banks": n, "gaussian_simulations": replicates, "rejections": successes,
            "planning_sd_ratio": ratio, "ceiling": threshold, "prefix_correlation": correlation,
            "numerical_power": numerical,
        })
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public_trial_root", type=Path)
    args = parser.parse_args()
    banks, times, inputs = load_pilot(args.public_trial_root)
    # Only the omitted footprint changes in each check. Keep the other fit fixed.
    by_footprint = {cap: footprint_cases(cap, banks[cap]) for cap in CAPS}
    summaries = sum(by_footprint.values(), [])
    omissions = [
        {"omitted_footprint": cap, "omitted_trial": idx + 1, "joint_80_bound_pairs": bottleneck(
            footprint_cases(cap, np.delete(banks[cap], idx, axis=0)) + by_footprint[other],
            "joint_80_bound_pairs",
        )}
        for cap, other in (CAPS, CAPS[::-1])
        for idx in range(7)
    ]
    grid = [
        scenario(ratio, ceiling, rho)
        for ceiling, ratios in ((.95, (.90,.93,.94)), (1.05, (.98,1.,1.02,1.04)))
        for ratio in ratios
        for rho in (0,.5,.8,.95)
    ]
    print(json.dumps({
        "scope": "Gaussian power planning on public EZmock 1",
        "power_targets": [.8, JOINT_TARGET],
        "component_alpha": ALPHA,
        "max_pair_search": LIMIT,
        "frozen_public_inputs": inputs,
        "paint_seconds_by_pair": times,
        "median_serial_paint_seconds_per_pair": float(np.median(times)),
        "pilot": summaries,
        "pilot_joint_80_bound_pairs": bottleneck(summaries, "joint_80_bound_pairs"),
        "pilot_marginal_80_bottleneck_pairs": bottleneck(summaries, "marginal_80_pairs"),
        "leave_one_out": omissions,
        "parametric_grid": grid,
        "direct_gaussian_validation": direct_simulation(),
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
