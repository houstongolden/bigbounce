"""Verify the least-favorable interval-depth law and replay the frozen simulations."""
from fractions import Fraction
from itertools import product
from math import comb
import json

import numpy as np

import analyze


def sharp_tail(mocks, depth):
    return Fraction(sum(comb(mocks - 1, k) for k in range(min(depth, mocks))), 2 ** (mocks - 1))


def matchings(values):
    if not values:
        yield ()
        return
    first, *rest = values
    for j, second in enumerate(rest):
        for tail in matchings(rest[:j] + rest[j + 1:]):
            yield ((first, second), *tail)


def enumeration():
    verified = []
    for n in range(1, 5):
        total = 2 ** (2 * n)
        expected = [sharp_tail(n, depth) * total for depth in range(n + 1)]
        maxima = [0] * (n + 1)
        orderings = 0
        for pairs in matchings(list(range(1, 2 * n + 1))):
            orderings += 1
            counts = [0] * (n + 1)
            for signs in product((-1, 1), repeat=2 * n):
                intervals = [
                    sorted((a * signs[a - 1], b * signs[b - 1])) for a, b in pairs
                ]
                observed = max(sum(a <= start <= b for a, b in intervals) for start, _ in intervals)
                lower = 1 + sum(a > 1 and signs[a - 1] != signs[b - 1] for a, b in pairs)
                assert observed >= lower
                for depth in range(observed, n + 1):
                    counts[depth] += 1
            maxima = [max(old, new) for old, new in zip(maxima, counts)]
            if all(b == a + 1 for a, b in pairs):
                assert counts == expected
        assert maxima == expected
        verified.append({"mocks": n, "pairings": orderings, "assignments_per_pairing": total})
    return verified


def cutoff(mocks):
    return max(depth for depth in range(mocks + 1) if sharp_tail(mocks, depth) <= Fraction(1, 20))


def main():
    checked = enumeration()
    thresholds = {}
    for n in (8, 9, 10, 16, 32, 64):
        previous = analyze.policy(n)["maximum_overlap"]
        revised = cutoff(n)
        thresholds[n] = {"previous": previous, "sharp": revised,
                         "sharp_size": str(sharp_tail(n, revised))}
    rules = {n: dict(analyze.policy(n), maximum_overlap=cutoff(n)) for n in (8, 16, 32, 64)}
    rng = np.random.default_rng(2026120919)
    gaussian = [
        analyze.simulate(rng, n, banks, tau, "gaussian", 12_000, rule)
        for n, rule in rules.items() for banks in (10, 40, 80) for tau in (0, .15, .3)
    ]
    rng = np.random.default_rng(2026120920)
    finite = [
        analyze.simulate(rng, n, 10, tau, mode, 20_000, rules[n])
        for n in (8, 16, 32)
        for tau, mode in ((0, "finite_common"), (.15, "finite_common"), (0, "finite_unequal"))
    ]
    parent = json.loads((analyze.ROOT / "result.json").read_text())
    for group, replay in (("gaussian_cells", gaussian), ("finite_cells", finite)):
        for before, after in zip(parent[group], replay, strict=True):
            assert before["kendall"] == after["kendall"]
            t = thresholds[after["mocks"]]
            assert before["profile"]["rejections"] <= after["profile"]["rejections"]
            if t["previous"] == t["sharp"]:
                assert before["profile"] == after["profile"]
    eligible = [cell for cell in gaussian if cell["tau"] == .15 and cell["profile"]["rate"] >= .8]
    cheapest = min((cell["total_banks"] for cell in eligible), default=None)
    print(json.dumps({
        "enumeration": checked,
        "rejection_cutoffs": thresholds,
        "gaussian_cells": gaussian,
        "finite_cells": finite,
        "lowest_80_percent_grid_cells": [cell for cell in eligible if cell["total_banks"] == cheapest],
    }, indent=2))


if __name__ == "__main__":
    main()
