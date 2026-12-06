"""Verify the unequal rectangular reduction by independent pair differences."""
from itertools import combinations
import json
from math import isclose, sqrt
from pathlib import Path
from statistics import mean, variance
import sys

raw=json.loads(Path(sys.argv[1]).read_text())
summary=json.loads(Path(sys.argv[2]).read_text())
base=raw["counts_minus_fkp_points"]
count=0
for name,item in summary["allocations"].items():
    n,m=item["draw_counts"]
    for k in range(len(raw["k_h_mpc"])):
        x=[[z[k] for z in row[:m]] for row in base[:n]]
        grand=mean(v for row in x for v in row)
        row_variance=variance(mean(row) for row in x)
        col_variance=variance(mean(col) for col in zip(*x,strict=True))
        i_var=mean((x[i][j]-x[i][l]-x[h][j]+x[h][l])**2
                   for i,h in combinations(range(n),2) for j,l in combinations(range(m),2))/4
        split=((row_variance-i_var/m)/n,(col_variance-i_var/n)/m,i_var/(n*m))
        assert isclose(grand,item["mean"][k],abs_tol=1e-12)
        assert all(isclose(a,b[k],abs_tol=1e-11) for a,b in zip(split,item["signed_variance"],strict=True))
        assert isclose(sqrt(sum(split)),item["se"][k],abs_tol=1e-11)
        count+=1
assert count==18 and raw["closure_error"]<1e-9 and raw["native_error"]<1e-9
print(json.dumps({"independently_verified_allocation_shells":count,
                  "crossed_means_variance_and_native_checks":True,"seed_fingerprints":sum(map(len,raw["fingerprints"]))}))
