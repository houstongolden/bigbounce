# Finite paint-bank variance for the DESI cross-mock pilot

**Planning result.** At ten banks per cap, the exact Gaussian variance of the log sample-SD ratio is 0.041558 in North and 0.039973 in South. These are 22.03% and 22.26% above the corresponding delta-method variances. The input correlations are measured from publicly released shell 9 development banks on EZmock 1. They are held fixed here. The comparison is 48/24 versus 32/32. No additional realization or reserved identity was read.

A [paired resampling sensitivity check](../blind-intake/EMPIRICAL-PAINT-NOISE.md) compares these values with the observed paint distribution in the released mock.

## Consequence for the 320-bank design

![Finite batch variance rises as batches shrink. Every 320-bank allocation shown stays below 36% modeled power.](finite-paint-variance.png)

The table assumes independent paint errors across caps and batches, the same cap-specific correlations across mocks, Gaussian mock effects, and known homogeneous noise. The power column uses a Gaussian approximation for the across-mock contrast with the exact within-mock variances plugged in. The earlier replicated F-test study estimated paint noise and gave lower power. Its unequal-noise experiment found inflated rejection under the null. The power below is a planning scenario.

| Eight mocks, banks per cap | Within-mock SD of the averaged North–South contrast | Approximate power at τ = 0.15 | τ at 80% |
| --- | ---: | ---: | ---: |
| One batch of 20 | 0.1862 | 28.8% | 0.3048 |
| Two independent batches of 10 | 0.2019 | 24.8% | 0.3305 |

Here τ is the between-mock SD of the true North–South log-SD contrast. In the replicated design the exact-moment SD of the cross-batch covariance is 0.04023 at τ = 0.15, versus a target covariance of 0.02250. This design is suited to measuring paint noise and checking how sensitive the estimate is to individual mocks.

Under the same known-noise model, a grid over 4–256 mocks and 5–80 banks per cap per batch first reaches the 80% target at 1,200 total banks for the one-batch design (8 × 2 × 75), or 1,248 for the two-batch design (8 × 2 × 2 × 39). These project to 53.4 and 55.5 summed serial CPU bank-hours at the earlier measured cap-specific rates. Data transfer, verification, and realization-dependent timing are outside those estimates. The grid does not select a transfer test or justify a compute order. The simulation may give different design choices if variances vary between mocks.

## Exact calculation and independent check

For n paired Gaussian banks standardized by their population SDs, demeaning gives ν = n−1 independent Gaussian contrast rows. Let U and V be their two sums of squares, ρ their row correlation and a = ν/2. The centered log-SD ratio is L = ½ log(U/V). Both marginal log means cancel. Each log variance is the trigamma ψ₁(a). The Kibble bivariate gamma Mellin transform has dependence factor ${}_2F_1(-s,-t;a;ρ²)$. Taking the mixed derivative at zero gives

```text
Cov(log U, log V) = sum from k = 1 of ρ^(2k) (k−1)! / [k (a)_k]
Var(L) = [ψ₁(a) − Cov(log U, log V)] / 2
```

Here (a)_k is the rising factorial. The recurrence bounds the omitted covariance tail by the next term divided by 1−ρ². For a separate numerical check, set q = exp(2x) and diagonalize the quadratic form U−qV. Its two eigenvalues per row are [1−q ± sqrt((1−q)² + 4q(1−ρ²))]/2. Thus its survival probability is an F(ν,ν) tail at the ratio of the magnitude of the negative eigenvalue to the positive one. Integrating 4x Pr(L>x) for x≥0 gives Var(L) by symmetry. The series and ratio integral agreed within 10⁻¹¹ on the full replay grid. Four independent simulations of 200,000 original Gaussian row sets checked the n=10 and n=20 results. A separate Codex GPT-6.2 Astra algebra review recovered both expressions and the ten-bank values. The entire JSON replay matched byte for byte on the Pro.

The covariance-estimator spread uses the two-batch moment formula from the [pilot diagnostics](../cross-mock-pilot-diagnostics/REPORT.md). The [earlier sizing study](../cross-mock-sizing/REPORT.md) gives the timing and delta baseline. The underlying bivariate gamma distribution is reviewed in [Nadarajah and Kotz](https://www.kurims.kyoto-u.ac.jp/EMIS/journals/em/docs/boletim/vol372/v37-2-a4-2006.pdf).

```sh
python3 -B finite-paint-variance.py ../north-tranche/reduction.json ../public-tranche/public-tranche-reduction.json > result.json
```

Replay environment on the Pro used Python 3.14, NumPy 2.5.5 and SciPy 1.18.1. See [the recorded results](result.json), [replay code](finite-paint-variance.py), and [plotting script](plot.py).
