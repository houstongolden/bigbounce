# One cutoff protects a finite nuisance grid at a cost in precision

For nominal 68.27% Gaussian-noise profile coverage, the largest cell-specific cutoff was 1.748. Protecting against uncertainty in all 12 calibrated quantiles raised the common cutoff to **2.732**. At two independently generated interstitial points this conservative rule covered **365/384 (95.1%)** and **328/384 (85.4%)**. The nearest-cell pointwise comparator covered 269/384 (70.1%) and 261/384 (68.0%). The higher coverage comes with larger accepted sets.

| Evaluation point: contrast, low/high bias | Common conservative cutoff, count/384 and Wilson 95% | Unadjusted maximum | Nearest pointwise | Threshold 1 |
|---|---:|---:|---:|---:|
| grid: 0, 2.15/2.45 | 360 (93.8%; 90.9%–95.8%) | 328/384 (85.4%) | 279/384 (72.7%) | 281/384 (73.2%) |
| grid: 120, 2.45/2.75 | 325 (84.6%; 80.7%–87.9%) | 267/384 (69.5%) | 245/384 (63.8%) | 204/384 (53.1%) |
| interstitial: 30, 2.25/2.65 | 365 (95.1%; 92.4%–96.8%) | 341/384 (88.8%) | 269/384 (70.1%) | 275/384 (71.6%) |
| interstitial: 90, 2.35/2.55 | 328 (85.4%; 81.5%–88.6%) | 280/384 (72.9%) | 261/384 (68.0%) | 225/384 (58.6%) |
| outside contrast: 240, 2.30/2.60 | 311 (81.0%; 76.8%–84.6%) | 274/384 (71.4%) | 226/384 (58.9%) | 222/384 (57.8%) |
| outside bias: 60, 1.85/2.95 | 362 (94.3%; 91.5%–96.2%) | 333/384 (86.7%) | 300/384 (78.1%) | 299/384 (77.9%) |

The [frozen design](protocol.md) specified 160 independent draws per training cell and independent seeds for all six evaluation cases. Within a cell the 125th of 160 calibration statistics is an upper confidence limit for the population 68.27th percentile. Taking the maximum gives a simultaneous confidence lower bound of 95.41% across these twelve cells by the binomial tail and union bound, conditional on this synthetic model and correct profiling. The unadjusted maximum uses rank 110. The nearest-cell comparison uses the true generating biases, information unavailable for real data. Evaluation intervals condition on the trained thresholds; the [receipt](results.json) includes Wilson intervals for every rule.

**Accepted-set size.** On 32 paired data sets, 13 candidate contrasts spanning −60 to +180 were each reprofiled. The conservative cutoff accepted 8.66 contrasts on average, compared with 6.72 for the unadjusted maximum and 5.25 for nearest-cell calibration. This costs 3.41 extra accepted contrast values per data set relative to the nearest-cell comparator. Of 32 conservative sets, 23 reached an edge and seven contained a gap between accepted grid values. Coarse counts therefore cannot be converted into a continuous interval width.

**Limits.** The four-dimensional model fixes the common generating fNL offset to zero, the covariance to its known synthetic value and the nuisance range to a small rectangular grid. Two successful interstitial checks and two outside probes cannot certify uniform coverage. The outside-bias case had 80/384 unconstrained fits and 82/384 constrained fits at a parameter bound. Boundary occurrence alone cannot explain coverage. More draws at high-quantile cells and independent evaluation across nuisance interiors would test whether a smaller conservative cutoff can recover precision.

The run took 67.7 seconds with one BLAS thread. Seventy-two optimizer starts required continuation; no trial was discarded. Only window and transfer templates were used. [Reproduction script](evaluate.py) · [Training and evaluation statistics](trials.csv). Run with the fit-dev environment and set OPENBLAS_NUM_THREADS and OMP_NUM_THREADS to 1.
