# What changes when the DESI quasar latitude test uses the window's redshift range?

The archived high-minus-low Galactic latitude contrast was −41.55 in local fNL. Its high and low fits reused full-survey products for 0.8 < z < 2.1 on a sample drawn from 0.8 < z < 3.1. The two fits also retained different numbers of data-vector elements. This pilot checks input compatibility. A calibrated significance requires new fits.

| Observed v1.5 subset | Original count | Count within window range |
|---|---:|---:|
| North Galactic Cap, low latitude | 290,069 | 209,119 |
| North Galactic Cap, high latitude | 482,146 | 346,794 |
| South Galactic Cap, low latitude | 125,604 | 90,535 |
| South Galactic Cap, high latitude | 293,020 | 210,383 |

All four original counts match the archived fits. The narrower selection excludes 334,008 of 1,190,839 quasars (28.05%). In the four development mock files, extending the upper cut from 2.1 to 3.1 adds zero rows. Thus mock 1 supports a lower-redshift reanalysis. The number-count check alone cannot predict the sign or size of a revised fNL difference.

## Reproduce the input checks

Use Python 3.11+ with compatible wheels for the pinned dependencies. From this directory, in a checkout that contains the original research files, run the following commands. The scripts check official catalog digests. Catalog downloads use roughly 2.53 GB on disk. The random pilot uses index 0 from both caps. Mock 1 is designated development data.

```sh
python3 diagnostics.py ../../desi_png_reproduction
cd pilot
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
sh run.sh
.venv/bin/python observed.py ../../../desi_png_reproduction/outputs
```

## Revised test design

1. Apply the same tracer, open redshift interval, weight definitions and Galactic cut to observed objects, mocks and the appropriate randoms. Document completeness weights separately for each catalog family.
2. Build per-cap, per-latitude windows and integral constraints from the matching randoms. Use fixed physical bin edges, the same finite modes, multipoles, model and nuisance priors on both sides. Quantify finite-random noise before selecting the random depth.
3. On development realizations, test recovery of the injected response, the common-support rule, paired null bias, and a control mask with comparable area and geometry. Clean mocks test geometry. Add imaging contamination injections or map-based tests to assess stellar density and extinction.
4. Estimate the variability of the high-minus-low statistic using both sides of each realization together. Account for calibration uncertainty and separate covariance estimation from null testing. Lock the estimator, decision threshold, independent realization split, mock count/precision target, dependencies and data-manifest hashes. An independent custodian records the digest and releases the designated holdout afterward.
5. Re-run observed spectra with the frozen pipeline. Treat holdout testing as prospective validation of the revised procedure. The original observed contrast was already inspected.

Primary sources include [DESI DR1](https://data.desi.lbl.gov/doc/releases/dr1/), [the full-shape product guide](https://data.desi.lbl.gov/doc/releases/dr1/vac/full-shape-bao-clustering/), and [public EZmock 1 catalogs](https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/mocks/EZmock/dark/v1/mock1/). Exact input URLs, sizes and hashes are in the pilot JSON records.
