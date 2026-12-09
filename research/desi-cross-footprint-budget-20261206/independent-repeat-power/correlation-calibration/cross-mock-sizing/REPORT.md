# How much cross-mock variation could a 320-bank study detect?

The Grok Bot review proposed eight independent realizations and twenty paints
per cap per realization to study transfer. This prospective calculation asks
how well that design could detect variation across realizations in the
North–South difference of log standard deviation ratios. The DESI release
documents 1,000 public EZmock realizations. This analysis uses only the two
published cap calibrations on EZmock 1 and leaves mock selection open.
[DESI DR1 mock release](https://data.desi.lbl.gov/doc/releases/dr1/#lss-mock-catalogs)

For paired Gaussian paint-bank outputs of correlation ρ, the first-order
sampling variance of the log ratio of sample standard deviations is
(1−ρ²)/(m−1) for m banks. This follows by applying the delta method to the
paired Gaussian sample variances. The scenario adds the two cap variances
assuming conditionally independent paint draws. It plugs in the measured
shell 9 correlations and treats the resulting within-mock variance v as known
and equal across mocks. The cap contrast across K independent mocks is modeled
as Gaussian with variance v+τ². Its residual sum of squares divided by v is
then a scaled χ² with K−1 degrees of freedom. The rejection cutoff is the
95th percentile of the unscaled χ².

With eight mocks and twenty banks per cap, the modeled power is **15.3%** at
τ=0.10, **31.4%** at τ=0.15, and **51.5%** at τ=0.20 on the log scale.
Eighty-percent power starts at τ≈**0.291**, about a 34% multiplicative change
per between-mock standard deviation. Eight mocks can pilot this question, but
these scenarios give weak sensitivity to modest heterogeneity. The
four-, five-, ten- and sixteen-mock reallocations at the same budget also fall
short of 80% power at τ=0.20 under this model.

The 320-bank design projects **14.24 summed serial bank-hours** at the observed
cap-specific local CPU rates. It omits transfer, verification and any
realization-specific timing variation. A 200,000-draw normal simulation per
scenario reproduced the chi-square planning powers to within 0.004. This
checks the arithmetic under the assumed model. It leaves finite-bank
approximation error, covariance between cap estimators, variable within-mock
precision and tails to be addressed before a frozen transfer study.

```sh
python3 -B size-heterogeneity.py ../north-tranche/reduction.json ../public-tranche/public-tranche-reduction.json
```
