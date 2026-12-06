"""Global nuisance calibration of a paired equivalence rule on hypothetical counts."""
import heapq
import json
from pathlib import Path

import numpy as np
from scipy.stats import binom

ROOT = Path(__file__).parent
PRIOR = ROOT.parent / "result.json"
GRID = np.round(np.arange(-4., .001, .02), 2)
SIZE_LIMIT = .049
ROUNDING_PAD = 1e-10
MAX_INTERVALS = 100_000


class Boundary:
    def __init__(self, n, margin, cutoff):
        self.n = n
        self.margin = margin
        self.d = np.arange(n + 1)
        self.mode = self.d / n
        # Round only toward greater rejection at a numerical cutoff tie.
        edge = (self.d + n * margin + cutoff * np.sqrt(np.maximum(self.d, 1))) / 2
        self.k = np.floor(edge + ROUNDING_PAD).astype(int)
        self.active = self.k >= 0

    def mass_at(self, q):
        theta = (1. + self.margin / q) / 2.
        return float(binom.pmf(self.d, self.n, q) @ binom.cdf(self.k, self.d, theta))

    def interval_upper(self, lo, hi):
        d = self.d[self.active]
        peak = binom.pmf(d, self.n, np.clip(self.mode[self.active], lo, hi))
        tail = binom.cdf(self.k[self.active], d, (1. + self.margin / hi) / 2.)
        return float(peak @ tail) + ROUNDING_PAD

    def certify(self, size_limit=SIZE_LIMIT):
        intervals = [(-self.interval_upper(self.margin, 1.), self.margin, 1.)]
        best = max(self.mass_at(self.margin), self.mass_at(1.))
        splits = 0
        while intervals:
            minus_upper, lo, hi = heapq.heappop(intervals)
            upper = -minus_upper
            if best >= size_limit:
                return dict(passed=False, lower=best, envelope=upper, splits=splits)
            if upper < size_limit:
                return dict(passed=True, lower=best, envelope=upper, splits=splits)
            if splits == MAX_INTERVALS:
                raise RuntimeError("Nuisance envelope exhausted the preregistered interval budget")
            mid = (lo + hi) / 2.
            best = max(best, self.mass_at(mid))
            for a, b in ((lo, mid), (mid, hi)):
                heapq.heappush(intervals, (-self.interval_upper(a, b), a, b))
            splits += 1
        raise RuntimeError("Empty envelope partition")

    def power(self, q, delta):
        theta = (1. + delta / q) / 2.
        mass = binom.cdf(self.k, self.d, theta) - binom.cdf(self.d - self.k - 1, self.d, theta)
        return float(binom.pmf(self.d, self.n, q) @ np.maximum(mass, 0.))


def select(n, margin, size_limit=SIZE_LIMIT):
    low, high = -1, len(GRID)
    verified = {}
    while high - low > 1:
        i = (high + low) // 2
        result = Boundary(n, margin, GRID[i]).certify(size_limit)
        verified[i] = result
        if result["passed"]:
            low = i
        else:
            high = i
    if low < 0 or high >= len(GRID):
        raise RuntimeError("Cutoff grid did not bracket its calibrated boundary")
    return Boundary(n, margin, GRID[low]), float(GRID[low]), float(GRID[high]), verified[low], verified[high]


def check_lattice_499(boundary, cutoff):
    comparisons = 0
    for d, ceiling in zip(boundary.d, boundary.k, strict=True):
        x = np.arange(d + 1)
        numerator = 100 * (2 * x - d) - boundary.n * round(100 * boundary.margin)
        direct = (numerator <= 0) & (numerator ** 2 >= round(100 * cutoff) ** 2 * max(d, 1))
        np.testing.assert_array_equal(direct, x <= ceiling)
        comparisons += len(x)
    return comparisons


def main():
    prior = json.loads(PRIOR.read_text())
    output = {}
    for n in prior["sizes"]:
        by_tolerance = {}
        for margin in (.01, .02):
            score, cutoff, first_fail, pass_bound, fail_bound = select(n, margin)
            mesh = np.linspace(margin, 1., 4001)
            scanned = np.array([score.mass_at(q) for q in mesh])
            maximum_index = scanned.argmax()
            if scanned[maximum_index] > pass_bound["envelope"] + ROUNDING_PAD:
                raise ValueError("Dense boundary scan exceeds the global upper bound")
            scenarios = []
            for row in prior["results"][str(n)]["scenarios"]:
                for entry in row["equivalence"]:
                    if entry["margin"] != margin:
                        continue
                    q, shift = row["discordance"], entry["shift"]
                    scenarios.append(dict(q=q, delta=shift, unconditional=score.power(q, shift),
                                          prior_confidence_construction=entry["probability"]))
            by_tolerance[str(margin)] = dict(cutoff=cutoff, first_failing_cutoff=first_fail,
                certified=pass_bound, next_grid_cutoff=fail_bound, dense_max=float(scanned[maximum_index]),
                dense_max_q=float(mesh[maximum_index]), lattice_checks=check_lattice_499(score, cutoff) if n == 499 else None,
                scenarios=scenarios)
        output[str(n)] = by_tolerance
    print(json.dumps(dict(results=output, target_size=.05, certification_ceiling=SIZE_LIMIT,
                          rounding_pad=ROUNDING_PAD), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
