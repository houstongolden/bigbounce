"""Independently enumerate the exact eight-mock rank distribution and test ties."""
import itertools
import json
import math

import numpy as np

from analyze import ROOT, maximum_overlap, inversion_distribution, iid_overlap_count

pairs = list(itertools.combinations(range(8), 2))
counts = [0] * 29
for permutation in itertools.permutations(range(8)):
    counts[sum(permutation[i] > permutation[j] for i, j in pairs)] += 1
assert counts == inversion_distribution(8)
assert iid_overlap_count(8, 1) == 1
assert iid_overlap_count(8, 8) == 2_027_025
assert sum(counts[:7]) <= math.factorial(8) * .05  # verify all exact cutoffs below

rng = np.random.default_rng(26521)
x = rng.integers(-5, 6, size=(500, 8))
y = rng.integers(-5, 6, size=(500, 8))
direct = []
for a, b in zip(x, y, strict=True):
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    direct.append(max(sum((lo <= endpoint) & (endpoint <= hi)) for endpoint in np.r_[lo, hi]))
assert np.array_equal(maximum_overlap(x, y), direct)
record = json.loads((ROOT / "result.json").read_text())
rule = record["rules"]["8"]
cutoff = rule["kendall_inversion_cutoff"]
assert sum(counts[:cutoff + 1]) / sum(counts) == rule["kendall_exchangeable_size"]
assert sum(counts[:cutoff + 2]) * 20 > sum(counts)
print(json.dumps({"exhaustive_rank_permutations": sum(counts), "checked_closed_interval_cases": len(direct),
                  "eight_mock_iid_no_overlap_probability": 1 / 2_027_025}, indent=2))
