"""Verify paired-prefix, crossed-axis Monte Carlo error and painting time."""

import argparse
from itertools import combinations
from pathlib import Path
import json

import numpy as np

from design import components

SHELLS = 9
DRAWS = 4096


def ratios_for_allocations(bank, allocation):
    estimates = {}
    for name, n, m in [("balanced", 32, 32), ("matched_budget", *allocation)]:
        cells = bank[:n, :m]
        coef = components(cells)
        # Independent interaction check using pairwise 2×2 contrasts.
        left, right = np.array(list(combinations(range(n), 2))).T
        low, high = np.array(list(combinations(range(m), 2))).T
        q_diff = cells[left] - cells[right]
        derived = ((q_diff[:, low] - q_diff[:, high])**2).mean(axis=(0, 1)) / 4
        np.testing.assert_allclose(coef[2], derived, rtol=2e-11, atol=1e-12)
        variance = np.array([1/n, 1/m, 1/(n*m)]) @ coef
        if not np.all(np.isfinite(variance) & (variance > 0)):
            raise ValueError("Nonpositive variance estimate")
        estimates[name] = {"signed_components": coef.tolist(), "mean": cells.mean(axis=(0,1)).tolist(),
                           "se": np.sqrt(variance).tolist()}
    return estimates


def bootstrap(bank, allocation, cap, stratified):
    n, m = allocation
    qsize, lsize = bank.shape[:2]
    rng = np.random.default_rng(np.random.SeedSequence([2026120783, cap, int(stratified)]))

    def sample(size, cut):
        if not stratified or cut == size:
            return rng.integers(0, size, size=(64, size))
        return np.concatenate([rng.integers(0, cut, size=(64, cut)),
                               rng.integers(cut, size, size=(64, size-cut))], axis=1)

    def variance(draws):
        _, q, l, _ = draws.shape
        row, col = draws.mean(axis=2), draws.mean(axis=1)
        resid = draws - row[:, :, None] - col[:, None, :] + draws.mean(axis=(1,2))[:,None,None]
        interaction = (resid**2).sum(axis=(1,2))/((q-1)*(l-1))
        return row.var(axis=1,ddof=1)/q + col.var(axis=1,ddof=1)/l - interaction/(q*l)

    stats = []
    for _ in range(DRAWS // 64):
        q, l = sample(qsize, min(32, n)), sample(lsize, min(32, m))
        draw = bank[q[:,:,None],l[:,None,:]]
        orig, new = variance(draw[:,:32,:32]), variance(draw[:,:n,:m])
        valid = np.all((orig > 0)&(new > 0),axis=1)
        ratio = np.full_like(orig, np.nan)
        ratio[valid] = np.sqrt(new[valid]/orig[valid])
        stats.append(ratio)
    return np.concatenate(stats)


def summarize(north, south, design):
    allocation = design["winner"]["allocation"]
    shape = (*map(lambda count: max(32, count), allocation), SHELLS)
    if north["k_h_mpc"] != south["k_h_mpc"] or len(north["k_h_mpc"]) != SHELLS:
        raise ValueError("Fourier grid mismatch")
    observed = {}
    overlap = set()
    simulation = {True: [], False: []}
    for index, (data, cap, seed) in enumerate(((north, "NGC_high", 2026120781), (south, "SGC_high", 2026120782))):
        n, m = allocation
        values = np.asarray(data["counts_minus_fkp_points"])
        if (values.shape != shape or not np.isfinite(values).all() or data["seed"] != seed
            or data["region"] != cap or data["allocations"] != {"balanced": [32,32], "matched_budget": allocation}):
            raise ValueError("Fresh sample does not match the frozen allocation")
        if not (data["native_error"] < 1e-9 and data["closure_error"] < 1e-9):
            raise ValueError("Numerical closure failed")
        q, l = data["fingerprints"]
        digests = set(q+l)
        if len(q) != shape[0] or len(l) != shape[1] or len(digests) != sum(shape[:2]) or overlap & digests:
            raise ValueError("Fresh fingerprint collision")
        overlap.update(digests)
        estimates = ratios_for_allocations(values, allocation)
        ratio = np.array(estimates["matched_budget"]["se"]) / estimates["balanced"]["se"]
        qtime, ltime = data["per_draw_seconds"]
        baseline_time = sum(qtime[:32]) + sum(ltime[:32])
        chosen_time = sum(qtime[:n]) + sum(ltime[:m])
        observed[cap] = {
            "observed": estimates, "se_ratio": ratio.tolist(), "greatest_shell_ratio": float(ratio.max()),
            "limiting_shell_h_mpc": data["k_h_mpc"][ratio.argmax()], "first_shell_pass": bool(ratio[0] <= .95),
            "all_shells_pass": bool(ratio.max() <= 1.05), "baseline_paint_seconds": baseline_time,
            "chosen_paint_seconds": chosen_time, "relative_paint_time": chosen_time/baseline_time,
            "paint_budget_pass": chosen_time <= baseline_time,
            "native_error": data["native_error"], "closure_error": data["closure_error"],
        }
        for stratified in simulation:
            simulation[stratified].append(bootstrap(values, allocation, index, stratified))

    sensitivity = {}
    for dtype, ratios in simulation.items():
        arr = np.stack(ratios, axis=1)
        arr = arr[np.isfinite(arr).all(axis=(1,2))]
        worst = arr.max(axis=(1,2))
        first = arr[:,:,0].max(axis=1)
        sensitivity["fixed_prefix_strata" if dtype else "exchangeable_prefix"] = {
            "requested_draws": DRAWS, "valid_draws": len(arr), "worst_first_shell_05_50_95": np.quantile(first,[.05,.5,.95]).tolist(),
            "worst_all_shell_05_50_95": np.quantile(worst,[.05,.5,.95]).tolist(),
            "proportion_passing_both_error_criteria": float(np.mean((first<=.95)&(worst<=1.05))),
        }
    return {"allocation": allocation, "k_h_mpc": north["k_h_mpc"], "fresh_disjoint_draws": len(overlap),
            "independently_checked_interaction_terms": 2*2*SHELLS,
            "all_point_criteria_pass": all(v["first_shell_pass"] and v["all_shells_pass"] and v["paint_budget_pass"]
                                           for v in observed.values()),
            "footprints": observed, "exploratory_resampling": sensitivity}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("north", "south", "design"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    print(json.dumps(summarize(*(json.loads(getattr(args, name).read_text())
                               for name in ("north","south","design"))), indent=2, allow_nan=False))
