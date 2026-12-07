# DESI painting budgets and the limits of fitted error ratios

The archived 39×32 banks projected that **48 QSO / 24 LRG** would meet both
error targets in **4,095 of 4,096** resampled component fits. Yet the fresh
paired-prefix test measured a northern first-shell ratio of **0.95085**,
just above the **0.95** target. A fitted variance ratio and a newly measured
prefix ratio answer different questions. The fitted calculation uses the
same component estimates for the candidate and its 32/32 baseline. The
fresh calculation estimates variance from two overlapping sets of realized
draws. [Fresh two-footprint replay](../RESULTS.md)

| Planning input | Cheapest split meeting the 95% fitted-scenario threshold | Worst-footprint predicted painting time vs. 32/32 | 48/24 fitted-scenario pass fraction |
| --- | ---: | ---: | ---: |
| Archived 39×32 trials | 36/24 | 87.07% | 99.98% |
| Equal-weight average of the archived and fresh bank fits | 40/21 | 84.81% | 100.00% |

These ratios are calculated from median per-tracer painting times held fixed
within each planning scenario. They do not measure wall time or cost.
The pooled input includes the fresh outcome and cannot independently
validate it. Neither minimum-budget split is ready for independent-mock
validation on the strength of these fits.

## Decision

Keep **32/32** as the independent-mock reference. If another development
allocation needs testing, freeze its sampling and measure the paired ratio
repeatedly on disjoint crossed banks. Compare those measured outcomes and
actual timing directly. The fitted pass fractions should not determine a
minimum compute budget by themselves.

The calculation resamples both tracer axes independently within each of
four disjoint banks and keeps all shell values grouped with their draw.
It accounts for the effect of component fit variability under that
resampling scheme. It has no calibration against future prefix estimates
or new mock realizations. The crossed bootstrap can distort the variance
components, and the reported binomial Monte Carlo errors describe numerical
sampling of the simulated scenarios only. [Crossed-array bootstrap
method](https://arxiv.org/abs/1106.2125)

## Verification

The Pro checked 302 distinct draw fingerprints, 2,025 candidate
allocations and 4,096 replicas per scenario. A separate scalar check
reproduced all 12 reported allocation rows. Codex/Astra independently
reviewed the minimization and inference scope. The JSON replay matched
byte for byte. No additional simulation, RunPod credit or reserved
catalog was used.

Supply the inputs in this order.

1. Archived northern trial `result.json` from the [transfer report](https://github.com/houstongolden/bigbounce/tree/32aa3838ddaf7bcce1ec929285ff57698a054096/research/desi-radial-ngc-transfer-20261206).
2. Archived southern trial `result.json` from the [allocation report](https://github.com/houstongolden/bigbounce/tree/41a56e7d3ec52c41fd1917a7968db55c65143ef2/research/desi-radial-minimax-20261206).
3. Fresh `result-NGC.json` from the [matched-budget replay](../).
4. Fresh `result-SGC.json` from the same replay.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python plan_budget.py "$OLD_NORTH" "$OLD_SOUTH" "$FRESH_NORTH" "$FRESH_SOUTH" > replay.json
cmp result.json replay.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python verify_selected.py "$OLD_NORTH" "$OLD_SOUTH" "$FRESH_NORTH" "$FRESH_SOUTH" result.json
```

[Protocol](PROTOCOL.md) · [Full planning scenarios](result.json)
