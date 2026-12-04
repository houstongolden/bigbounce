# DESI synthetic contrast coverage improves with pointwise calibration

The critical value for nominal 68.27% profile-likelihood coverage was **0.8834 at zero injected contrast** and **1.5180 at +120**. Using the matching critical value on independently seeded evaluation draws gave 67.8% and 70.8% coverage, respectively. Applying the null critical value at +120 gave only 55.3%. For this model, a threshold calibrated at the null is unsuitable for use across both injected contrasts.

| True high-minus-low fNL | Critical value used | Covered / evaluated | Coverage [95% interval] |
|---:|---|---:|---|
| 0 | own (0.8834) | 521/768 | 67.8% [64.5, 71.0] |
| 0 | swapped (1.5180) | 631/768 | 82.2% [79.3, 84.7] |
| 0 | plain (1.0000) | 546/768 | 71.1% [67.8, 74.2] |
| 120 | own (1.5180) | 544/768 | 70.8% [67.5, 73.9] |
| 120 | swapped (0.8834) | 425/768 | 55.3% [51.8, 58.8] |
| 120 | plain (1.0000) | 451/768 | 58.7% [55.2, 62.2] |

“Own” uses the threshold trained at the tested truth. “Swapped” uses the threshold trained at the other truth. Each threshold is order statistic 263 of 384 independent calibration draws. Its distribution-free 95% population-quantile interval was [0.6885, 1.0030] at zero and [1.3359, 1.7319] at +120. Table intervals are Wilson intervals for evaluation uncertainty conditional on the realized thresholds. The evaluations are paired within truth: swapping thresholds added 110 acceptances at zero and lost 119 at +120. Compared to threshold 1, pointwise calibration restored 93 acceptances at +120.

The fitted models used hard parameter bounds. Across 768 evaluation draws per truth, unconstrained fits reached a boundary once at zero and four times at +120. Constrained fits reached a boundary once and three times, respectively. Twenty optimizer starts needed continuation across the full experiment; all 2,304 trials finished in 37.1 seconds. Those counts neither diagnose a mechanism for the threshold difference nor resolve whether the profile confidence sets are disconnected.

For an interval covering a range of parameters, calibrate candidate contrasts across a prespecified grid of plausible generating biases and other nuisance values, then independently check coverage between grid points. This result only tests contrasts 0 and +120 at generating biases 2.3 and 2.6, using a known synthetic covariance and fixed development windows. The two pointwise values do not justify interpolation or establish uniform coverage. No observed bandpowers or held-out survey outcomes entered the experiment.

[Prespecified design](pointwise-calibration-protocol.md) · [Code](pointwise_calibration.py) · [Summary, hashes and paired discordances](pointwise-calibration-results.json) · [All draws](pointwise-calibration-trials.csv). Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python pointwise_calibration.py` in the fit-dev environment.
