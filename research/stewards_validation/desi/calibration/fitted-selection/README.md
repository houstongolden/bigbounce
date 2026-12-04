# How much does knowing the true galaxy biases help calibration?

An observer can profile both galaxy biases at each trial contrast and use those fitted biases to select a calibration cell. At a true high-minus-low local non-Gaussianity contrast of +90 with biases (2.35, 2.55), the implementable procedure covered **236/384 = 61.46%** for a nominal 68.27% confidence set. Its 95% Wilson interval was **56.50–66.19%** (rounded). The same data passed in 265/384 cases when the true biases were supplied to the selector. All 29 differing decisions went in one direction. The exact two-sided paired test gave p = 3.73 × 10⁻⁹, or 1.86 × 10⁻⁸ after Holm correction across six planned comparisons. The oracle's apparent performance concealed undercoverage at this point.

![Coverage and conditional 95% Wilson intervals across six generating conditions, with all exact counts tabulated below](coverage.png)

| True contrast, low/high bias | Fitted | True biases supplied | Common cutoff | Wilks | Different selected cell | Fitted only / oracle only |
|---|---:|---:|---:|---:|---:|---:|
| 0, 2.15 / 2.45 | 255 | 262 | 357 | 263 | 162 | 0 / 7 |
| 120, 2.45 / 2.75 | 249 | 246 | 314 | 209 | 105 | 3 / 0 |
| 30, 2.25 / 2.65 | 262 | 263 | 360 | 270 | 255 | 1 / 2 |
| 90, 2.35 / 2.55 | 236 | 265 | 325 | 220 | 254 | 0 / 29 |
| 240, 2.30 / 2.60 | 268 | 237 | 333 | 230 | 335 | 31 / 0 |
| 60, 1.85 / 2.95 | 301 | 301 | 365 | 298 | 10 | 0 / 0 |

Each row has 384 observations. At +240, outside the trained contrast range, estimating the biases *increased* coverage by 31/384. Fitting biases can change the threshold in either direction. The +90 case had 254 changes of selected cell but only 29 changes of acceptance. The Holm test compares paired procedures, while the displayed marginal Wilson intervals are pointwise and condition on the frozen training thresholds. They do not account for mock fidelity or uncertainty in the model, covariance or training thresholds. All six truth settings use zero common generating offset.

The same four development survey windows, ten whitened shapes and frozen 12-cell training cutoffs enter all four rules. At each tested contrast the fitted rule minimizes the constrained least-squares objective and takes the closest calibration cell to the estimated biases. Inverting the tests constructs a confidence set without knowing the true biases. Here we checked inclusion of the known contrast on fresh *synthetic* samples. No measured density amplitudes or reserved mock outcomes entered the study. Directly calibrating the entire selection-and-test procedure on an independent development sample is the next empirical test.

[Prespecified protocol](protocol.md) · [Code](evaluate.py) · [Exact counts, intervals and paired tests](results.json) · [All 2,304 trials](trials.csv) · [Figure script](figure.py). With the fit-dev dependencies, run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python evaluate.py` in this directory. The reference run took 30.2 seconds with 18 optimizer continuations and no dropped trials.
