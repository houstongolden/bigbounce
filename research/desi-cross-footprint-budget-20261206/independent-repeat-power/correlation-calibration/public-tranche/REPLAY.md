# Offline reduction of the forty-bank public South tranche

Run after all 40 receipts have committed. From this source directory, use NumPy
with the same public scratch inputs as the 40-bank runner. Write the reduction
beside the bank directory.

```sh
tranche_root="$HOME/Code/science-stewards/desi-independent-repeat-power"
/usr/local/bin/python3 -B reduce_tranche.py \
  "$tranche_root/public-tranche-banks" \
  "$tranche_root/immutable-replay" \
  "../../public-repeat-pilot/banks" \
  "$tranche_root/painter-replay/archive" \
  > "$tranche_root/public-tranche-reduction.json"
```

The reducer reads committed directories in frozen seed order, checks the raw
file against each receipt and validates the cumulative lineage. It recomputes
painting time from the per-draw timings and reports receipt and raw SHA-256
digests. Total bank wall time is the sum of the per-bank receipt times. The
reducer does not read the contents of incomplete attempts.

Each observation pairs the mean of the 48×24 challenger prefix with the mean of
the 32×32 reference prefix from one bank. SD ratios divide challenger sample SD
by reference sample SD. Leave-one-out omits both members of a pair. The paired
bootstrap samples 40 bank indices with replacement on each of 65,536 PCG64 draws
at seed 2026121241 and uses linear 2.5th and 97.5th percentiles. The Fisher
sensitivity interval applies the standard normal cutoff on Fisher's z scale.

The influence share is the largest absolute centered value of
`a*b - rho*(a*a+b*b)/2`, divided by the sum of their absolute centered values,
with `a` and `b` standardized across banks. The shell 9 covariance diagnostics
use the centered sum and difference `x+1.05*y` and `1.05*y-x` from the prior
pilot method. No decision or cutoff is applied to those diagnostics.

Undefined quantities are JSON null. If any bootstrap draw or leave-one-out
estimate is undefined for a particular endpoint, its interval is null and
the output records the undefined count. Fisher and Gaussian test transforms
are undefined for perfect correlations. The influence share is undefined when
influence has zero spread or the sample correlation reaches ±1.

The offline smoke test lives at
`~/Code/science-stewards/desi-tranche-reduction-test/verify_fixture.py`. It
generates synthetic banks in a temporary directory under that scratch folder
from the four archived pilot raw files, and invokes the reducer with
`--synthetic-fixture`. These outputs establish software behavior only.
