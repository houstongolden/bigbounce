"""Independently check field estimates with pair differences and seed custody."""
from itertools import combinations
import json
from math import isclose, sqrt
from pathlib import Path
from statistics import mean, variance
import sys


def read(path):
    return json.loads(Path(path).read_text())


raw, summary, design, earlier, reference = map(read, sys.argv[1:])
old = {h for bank in (design, earlier) for axis in bank["fingerprints"] for h in axis}
old.update(h for draw in reference["regions"]["SGC_high"]["draws"] for h in draw["uniform_sha256"])
hashes = [h for axis in raw["fingerprints"] for h in axis]
assert len(set(hashes)) == len(hashes) == 71 and not (set(hashes) & old)
assert raw["native_error"] < 1e-9 and raw["closure_error"] < 1e-9

checks = 0
for name, (n, m) in raw["allocations"].items():
    obs = summary["observed"][name]
    for k in range(9):
        cells = [[entry[k] for entry in row[:m]] for row in raw["counts_minus_fkp_points"][:n]]
        interaction = mean((cells[i][j]-cells[h][j]-cells[i][l]+cells[h][l])**2
                           for i,h in combinations(range(n),2) for j,l in combinations(range(m),2))/4
        a = variance(mean(row) for row in cells)-interaction/m
        b = variance(mean(col) for col in zip(*cells, strict=True))-interaction/n
        se = sqrt(a/n + b/m + interaction/(n*m))
        assert isclose(se, obs["se"][k], abs_tol=1e-11)
        assert isclose(mean(v for row in cells for v in row), obs["mean"][k], abs_tol=1e-11)
        for got, expect in zip((a,b,interaction), (axis[k] for axis in obs["field_components_signed"]), strict=True):
            assert isclose(got, expect, rel_tol=1e-10, abs_tol=1e-11)
        checks += 1
ratios = [a/b for a,b in zip(summary["observed"]["minimax"]["se"],summary["observed"]["balanced"]["se"],strict=True)]
assert ratios == summary["fresh_se_ratios"]
assert (ratios[0] <= .95) == summary["first_shell_pass"]
assert (max(ratios) <= 1.05) == summary["maximum_shell_pass"]
print(json.dumps({"independent_allocation_shell_checks": checks, "disjoint_fresh_seed_fingerprints": len(hashes),
                  "native_and_bilinear_closure": True}))
