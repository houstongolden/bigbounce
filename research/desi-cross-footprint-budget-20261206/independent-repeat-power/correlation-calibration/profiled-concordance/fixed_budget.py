"""Compare prespecified eight-, nine-, and ten-mock designs at 320 paint banks."""
import json
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

import analyze
from sharp_calibration import cutoff


def direct_overlap(x, y):
    lower, upper = np.minimum(x, y), np.maximum(x, y)
    return np.asarray([
        max(sum(a <= point <= b for a, b in zip(lo, hi, strict=True)) for point in lo)
        for lo, hi in zip(lower, upper, strict=True)
    ])


def compare(allocation, tau, seed, trials):
    n = len(allocation)
    rng = np.random.default_rng(seed)
    previous, sharp = analyze.policy(n)["maximum_overlap"], cutoff(n)
    banks = np.asarray(allocation)[None, :, None]
    assert 4 * int(banks.sum()) == 320
    depths = []
    for start in range(0, trials, 1024):
        shape = (min(1024, trials - start), n, 2)
        between = tau * rng.normal(size=(*shape[:2], 1))
        values = (between + analyze.finite_ratio(rng, shape, banks, analyze.RHO[0])
                  - analyze.finite_ratio(rng, shape, banks, analyze.RHO[1]))
        x, y = values[:, :, 0], values[:, :, 1]
        depth = analyze.maximum_overlap(x, y)
        if start == 0:
            assert np.array_equal(depth[:64], direct_overlap(x[:64], y[:64]))
        depths.append(depth)
    overlaps = np.concatenate(depths)

    def receipt(limit):
        matches = int(np.count_nonzero(overlaps <= limit))
        interval = binomtest(matches, trials).proportion_ci(method="wilson")
        return {"cutoff": limit, "rejections": matches, "rate": matches / trials,
                "wilson_95": [interval.low, interval.high]}

    return {"mocks": n, "banks_per_cap_per_batch": allocation, "between_mock_log_sd": tau,
            "trials": trials, "previous": receipt(previous), "sharp": receipt(sharp)}


def main():
    allocations = [[10] * 8, [8, *([9] * 8)], [8] * 10]
    cells = [(a, tau) for a in allocations for tau in (0, .15, .30)]
    children = np.random.SeedSequence(2026121001).spawn(len(cells))
    results = [
        compare(a, tau, seed, 100_000)
        for (a, tau), seed in zip(cells, children, strict=True)
    ]
    print(json.dumps({"total_banks": 320, "seed": 2026121001, "results": results}, indent=2))


if __name__ == "__main__":
    main()
