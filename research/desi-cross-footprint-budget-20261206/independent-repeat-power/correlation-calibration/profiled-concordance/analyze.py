"""Compare profiled concordance and exact ranks for replicated DESI contrasts."""
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import binom, binomtest

ROOT = Path(__file__).resolve().parent
ALPHA = .05

for line in (ROOT / "inputs.sha256").read_text().splitlines():
    digest, filename = line.split(maxsplit=1)
    assert hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() == digest
spec = importlib.util.spec_from_file_location("finite_variance", ROOT / "finite-paint-variance.py")
moments = importlib.util.module_from_spec(spec)
spec.loader.exec_module(moments)
RHO = [row["correlation"] for row in json.loads((ROOT / "calibration.json").read_text())["caps"]]


def inversion_distribution(mocks):
    counts = [1]
    for width in range(2, mocks + 1):
        sums = list(itertools.accumulate([0, *counts]))
        counts = [
            sums[min(i + 1, len(counts))] - sums[max(i - width + 1, 0)]
            for i in range(len(counts) + width - 1)
        ]
    assert sum(counts) == math.factorial(mocks)
    return counts


def largest_rejecting_inversion(counts):
    total = sum(counts)
    tail = 0
    for count, frequency in enumerate(counts):
        tail += frequency
        if 20 * tail > total:
            return count - 1
    raise AssertionError("Distribution has no upper limit")


def maximum_overlap(x, y):
    lower, upper = np.minimum(x, y), np.maximum(x, y)
    endpoints = np.concatenate((lower, upper), axis=1)
    order = np.argsort(endpoints, axis=1, kind="stable")  # starts before ends at ties
    return np.cumsum(np.where(order < lower.shape[1], 1, -1), axis=1).max(axis=1)


def iid_overlap_count(mocks, bound):
    states = {0: 1}
    for endpoint in range(2 * mocks):
        next_states = {}
        for opened, paths in states.items():
            started = (endpoint + opened) // 2
            if opened < bound and started < mocks:
                next_states[opened + 1] = next_states.get(opened + 1, 0) + paths
            if opened:
                next_states[opened - 1] = next_states.get(opened - 1, 0) + paths * opened
        states = next_states
    return states.get(0, 0)


def policy(mocks):
    allowable_overlap = mocks - int(binom.isf(ALPHA, mocks, .5)) - 1
    counts = inversion_distribution(mocks)
    inversion_cutoff = largest_rejecting_inversion(counts)
    matchings = math.prod(range(1, 2 * mocks, 2))
    assert iid_overlap_count(mocks, mocks) == matchings
    return {
        "maximum_overlap": allowable_overlap,
        "fixed_center_bound": float(binom.sf(mocks - allowable_overlap - 1, mocks, .5)),
        "iid_profile_size": iid_overlap_count(mocks, allowable_overlap) / matchings,
        "kendall_inversion_cutoff": inversion_cutoff,
        "kendall_exchangeable_size": sum(counts[:inversion_cutoff + 1]) / sum(counts),
    }


def finite_ratio(rng, shape, banks, rho):
    nu = banks - 1
    x = rng.chisquare(nu, size=shape)
    scale = np.sqrt(1 - rho**2)
    y = (rho * np.sqrt(x) + scale * rng.normal(size=shape))**2 + scale**2 * rng.chisquare(nu - 1, size=shape)
    return .5 * np.log(x / y)


def simulate(rng, mocks, banks, tau, mode, trials, rules):
    variance = sum(moments.series_variance(banks, rho) for rho in RHO)
    pairs = np.triu_indices(mocks, 1)
    profile = kendall = 0
    for start in range(0, trials, 256):
        shape = (min(256, trials - start), mocks, 2)
        if mode == "gaussian":
            errors = math.sqrt(variance) * rng.normal(size=shape)
        else:
            rho = RHO[0] if mode == "finite_common" else np.where(np.arange(mocks) < mocks // 2, .6, .95)[None, :, None]
            errors = finite_ratio(rng, shape, banks, rho) - finite_ratio(rng, shape, banks, RHO[1])
        sample = errors + tau * rng.normal(size=shape[:2] + (1,))
        x, y = sample[:, :, 0], sample[:, :, 1]
        profile += int(np.sum(maximum_overlap(x, y) <= rules["maximum_overlap"]))
        rank_after_sorting = np.take_along_axis(y, np.argsort(x, axis=1), axis=1)
        inversion_count = (rank_after_sorting[:, pairs[0]] > rank_after_sorting[:, pairs[1]]).sum(axis=1)
        kendall += int(np.sum(inversion_count <= rules["kendall_inversion_cutoff"]))

    def receipt(successes):
        ci = binomtest(successes, trials).proportion_ci(method="wilson")
        return {"rejections": successes, "rate": successes / trials, "wilson_95": [ci.low, ci.high]}

    return {"mocks": mocks, "banks_per_cap_per_batch": banks, "total_banks": mocks * banks * 4,
            "tau": tau, "scenario": mode, "trials": trials, "profile": receipt(profile), "kendall": receipt(kendall)}


def main():
    rules = {mocks: policy(mocks) for mocks in (8, 16, 32, 64)}
    rng = np.random.default_rng(2026120919)
    gaussian = [
        simulate(rng, mocks, banks, tau, "gaussian", 12_000, rule)
        for mocks, rule in rules.items() for banks in (10, 40, 80) for tau in (0, .15, .3)
    ]
    rng = np.random.default_rng(2026120920)
    finite = [
        simulate(rng, mocks, 10, tau, mode, 20_000, rules[mocks])
        for mocks in (8, 16, 32) for tau, mode in ((0, "finite_common"), (.15, "finite_common"), (0, "finite_unequal"))
    ]
    minima = {}
    for name in ("profile", "kendall"):
        eligible = [cell for cell in gaussian if cell["tau"] == .15 and cell[name]["rate"] >= .8]
        minima[name] = min(eligible, key=lambda cell: cell["total_banks"]) if eligible else None
    print(json.dumps({"rules": rules, "gaussian_cells": gaussian, "finite_cells": finite,
                      "lowest_80_percent_by_banks": minima}, indent=2))


if __name__ == "__main__":
    main()
