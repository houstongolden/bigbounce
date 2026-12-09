# Paint-noise sensitivity on released DESI EZmock 1

At ten banks per cap, empirical resampling gives about 17% less paint variance than the correlation-matched Gaussian model in North and about 0.6% more in South. The 20-bank comparison gives about 15% less in North and 5% less in South. This is a stress test on one released mock. It provides a reference for interpreting the eight-mock pilot without changing its design or supplying a cross-mock calibration.

![Variance ratios for North and South. Points use 40 archived banks. Lines show the range from removing one bank and refitting both estimates. The vertical reference denotes equal variance.](empirical-paint-noise.png)

| Cap and batch size | Empirical variance | Gaussian variance | Variance ratio after deleting one bank and refitting |
| --- | ---: | ---: | ---: |
| North · 10 | 0.03468 | 0.04156 | 0.605–0.939 |
| South · 10 | 0.04021 | 0.03997 | 0.953–1.055 |
| North · 20 | 0.01504 | 0.01768 | 0.482–1.030 |
| South · 20 | 0.01613 | 0.01699 | 0.881–1.069 |

Each source bank contributes the paired shell-9 means for 48/24 and 32/32. Within each footprint, draw whole pairs with replacement and compute the log ratio of the two sample standard deviations. The archive comparison verifies 40 pins per footprint against the published ledgers and rejects repeated draw fingerprints across both footprints. The variance uses 200,000 resamples per batch size. It is conditional on the observed 40 paired rows in that footprint. The exact [Gaussian reference](../finite-paint-variance/REPORT.md) uses the same correlation as those rows.

The mean log ratio at ten banks shifts from the full empirical log ratio by +0.0045 in North and +0.0034 in South. The recorded Monte Carlo errors quantify resampling error alone. A Claude Code Sonnet 5.5 review pointed out that deleting a bank can shift the Gaussian correlation estimate as well as the empirical variance. Each deletion therefore uses 10,000 resamples and a Gaussian reference recomputed from the retained pairs. The ranges describe sensitivity to individual archived banks. Additional resamples cannot settle how the noise law changes between mock realizations. Fresh independent batches on the approved mocks are needed to answer that question.

```sh
python3 -B empirical_paint_noise.py NORTH_BANK_ARCHIVE SOUTH_BANK_ARCHIVE > empirical-paint-noise.json
python3 -B plot_empirical_paint_noise.py
```

See the [numerical output](empirical-paint-noise.json), the [resampling code](empirical_paint_noise.py), and the [plot source](plot_empirical_paint_noise.py).
