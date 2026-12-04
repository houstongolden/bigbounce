# Nonlinear DESI mock coverage depends on the injected contrast

With a true high-minus-low local fNL contrast of +120, the nominal 68.27% profile confidence set contained the truth in **209 of 384 trials (54.4%)** under both known and estimated covariance. With a true contrast of zero, it covered in 274/384 (71.4%) under known covariance. Holding the compression operator fixed preserves likelihood ratios; assigning a one-degree-of-freedom chi-square cutoff to those ratios is a separate calibration assumption. The nonzero-injection undercoverage already appears when the covariance is known.

| Injected contrast | Fit covariance | Nominal 68.27%: count/384, coverage [Wilson 95% interval] | Nominal 95%: count/384, coverage [Wilson 95% interval] |
|---:|---|---|---|
| 0 | Known | 274/384, 71.4% [66.6, 75.6] | 375/384, 97.7% [95.6, 98.8] |
| 0 | 401 training draws | 272/384, 70.8% [66.1, 75.2] | 376/384, 97.9% [95.9, 98.9] |
| 0 | Half-noise control | 143/384, 37.2% [32.6, 42.2] | 272/384, 70.8% [66.1, 75.2] |
| 120 | Known | 209/384, 54.4% [49.4, 59.3] | 359/384, 93.5% [90.6, 95.6] |
| 120 | 401 training draws | 209/384, 54.4% [49.4, 59.3] | 355/384, 92.4% [89.4, 94.7] |
| 120 | Half-noise control | 105/384, 27.3% [23.1, 32.0] | 204/384, 53.1% [48.1, 58.1] |

The failure control reports half the true standard deviations. At +120 it covered only 105/384 times at the lower cutoff. The known- and trained-covariance fits within each trial share synthetic data, so their counts are paired. The binomial intervals quantify Monte Carlo error within each setting.

The [prespecified protocol](nonlinear-coverage-protocol.md) gives the bias values, priors' effective domain (hard parameter bounds), synthetic bandpower noise scale, seed and thresholds. Coverage was evaluated by inverting the nonlinear profile statistic at the injected value. The test uses 10 compressed Gaussian coordinates distributed as the projection of 72 noisy bandpowers, fixed CAMB templates and development-mock survey windows. Training covariance is estimated independently in each realization; Hartlap scaling does not guarantee profile coverage. This simulation uses no observed sky bandpowers or holdout outcomes and cannot establish survey coverage.

The single-threaded calculation took 24.1 seconds. All 768 trials finished. Ten initial optimization starts exhausted a 500-evaluation budget; continuation from the same iterate with bounded dogbox completed each one. No trial or threshold changed. Known-covariance free fits reached a parameter boundary in 3/384 null trials and 1/384 nonzero trials. A post hoc basin check on the first 12 trials of each injection used nine combinations of low/high starting fNL at −900, 0, +900 and five constrained starts. Its maximum change in profile statistic was 1.57×10⁻⁷ with no threshold crossings. This is a subset check, not a proof of global optimality.

Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python nonlinear_coverage.py` in the fit-dev environment. The [summary](nonlinear-coverage-results.json) includes input hashes and boundary counts; the [trial statistics](nonlinear-coverage-trials.csv) retain all 2,304 metric-level results. The trial file reproduced byte-for-byte on rerun (SHA-256 `380cd67af147588d99c8828e835f8c1414597268c6e15c3459b055ba484914e3`).
