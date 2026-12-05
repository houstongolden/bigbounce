# Frozen affine compression on released DESI mock 1

The matched rank-ten projection retains the population high-minus-low contrast (−2.388). The identity-metric projection shifts that target to −7.068 even when fitted using its exact compressed covariance. All 72 bands contribute to both estimators. Each latitude has a bias and amplitude shared across caps and multipoles.

| Training vectors | Metric | RMSE about own target | RMSE about full target | Paired 95% interval for own-target RMSE change vs full | Opposite sign / 192 |
|---:|---|---:|---:|---:|---:|
| 192 | full | 31.45 | 31.45 | reference | 92 |
| 192 | population | 5.41 | 5.41 | -31.53 to -20.42 | 55 |
| 192 | identity | 21.17 | 20.43 | -16.53 to -4.11 | 44 |
| 384 | full | 17.66 | 17.66 | reference | 71 |
| 384 | population | 3.47 | 3.47 | -19.63 to -8.14 | 51 |
| 384 | identity | 9.70 | 10.38 | -14.74 to -1.18 | 17 |
| 768 | full | 8.99 | 8.99 | reference | 57 |
| 768 | population | 2.28 | 2.28 | -10.43 to -3.14 | 33 |
| 768 | identity | 3.24 | 5.78 | -9.43 to -2.16 | 3 |

Intervals use 10,000 percentile bootstrap replicates over 192 independent training streams paired across arms. Sizes use nested samples. The JSON includes exact binomial 95% intervals for opposite signs and empirical contrast quantiles. The matched population metric is an oracle. The identity projection increases both target displacement and training scatter relative to that benchmark. Results quantify training randomness conditional on one development vector and a synthetic covariance law. Sky significance and survey coverage remain unmeasured.

Run compare.py with the existing fit-dev Python and one OpenMP/BLAS thread. The program uses the archived full-covariance stream fits and verifies their window hashes and population fit. Both operators are frozen before training. It checks the affine offset and constant discarded square at 128 parameter settings per metric, compares a full-rank orthogonal change of basis against the raw fit and verifies matched compression against all four raw fitted parameters. Every fit uses the bounded physical model, analytic Jacobian and nine starts. Sign counts use each arm’s own population sign.

[All stream fits and intervals](results.json) · [Reproduction](compare.py) · [Full-covariance experiment](../README.md)
