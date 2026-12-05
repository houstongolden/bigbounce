# Does the development mock look like a realization of the physical response model?

The relaxed and physical high-minus-low product estimates differed by **922.81** on development mock 1. In draws from the declared Gaussian noise model, a gap at least that large appeared **0, 3 and 3 times out of 512** across three generating means. The total residual improvement of **50.74** was less exceptional. The two diagnostics answer different questions: one singles out the response-product direction, and the other counts disagreement across all ten fitted coefficients.

| Generating mean (low / high amplitude) | Absolute product gap ≥ 922.81 | 95th percentile of absolute gap | Residual improvement ≥ 50.74 |
|---|---:|---:|---:|
| Fitted mock-1 physical mean | 0/512 | 609.58 | 36/512 |
| Interior, 0 / 0 | 3/512 | 611.80 | 40/512 |
| Interior, −50 / +50 | 3/512 | 600.92 | 25/512 |

At the fitted development mean, 0/512 gives a one-sided 95% binomial upper limit of 0.584% under the specified generator. That mean and the product diagnostic were chosen using mock 1. These numbers describe simulations conditional on the selected diagnostic and generating means. A calibrated survey probability would require real ensemble validation with prospectively chosen statistics. The two held-out populations needed for empirical covariance and independent validation were left unopened.

## Why the residual improvement alone gives a weak test

With equal weights, the unconstrained fit projects onto a ten-dimensional affine space. Within this space the physical fit is restricted to the bias and amplitude surface. At every feasible physical truth, the squared distance to the best physical mean is bounded above by the squared distance to the true mean, which is the projected Gaussian noise norm. Under the recorded synthetic covariance this upper envelope exceeds 50.74 with probability **28.13%**. This is an upper bound on the physical model exceedance probability, not its value. A positive chi-square mixture with 169 terms and less than 10⁻¹² omitted probability gave 0.28127767; the separate 500,000-draw check gave 0.28159.

The calculation projects both regional fits onto fixed orthonormal bases, verifies the mock-1 improvement against the original 72-band residuals, then compares fits on the same Gaussian realization. Moving from amplitude to response-product coordinates gives two feasible triangles per region, including the zero-response point. The solver compares interior candidates and every stationary point of the quartic on each edge. An independent differential-evolution pass checks selected regional fits. The interior search is numerical; the uniform envelope follows analytically and is independent of that search.

**Next empirical test.** Freeze the product-gap and residual-improvement statistics on the development split, estimate their joint variability with independently allocated mock catalogs, then evaluate them on the untouched validation split. This distinguishes a poor noise law, an inadequate physical mean, and an unusual single realization more directly than changing amplitude priors alone. The present experiment does not discriminate those explanations.

[Frozen protocol](protocol.md) · [Counts, hashes and solver check](results.json) · [Paired-fit evaluator](evaluate.py) · [Deterministic envelope](exact_envelope.py) · [Envelope receipt](envelope.json)

## Which measured bands contribute the gap?

![Signed contributions from all 72 development bandpowers and full single-bin refits](band-influence.png)

The two lowest-k quadrupole bands in the low-latitude northern cap contribute **+369.86 and +303.42** to the full signed gap of +922.81. Their wavelengths correspond to k≈0.00316 and 0.00508 h/Mpc. Across all regions and bins the quadrupole contributes +847.24 and the monopole +75.57. Summing absolute elementary contributions gives 1,527.06; the quadrupole accounts for 91.0% of that total. The largest cap accounts for 62.1% and the largest bin for 41.5%, below the frozen 75% and 50% concentration flags.

For each band the signed contribution is its measured residual from the full physical fit multiplied by its fixed weight in the relaxed contrast. Since the physical mean lies in the relaxed model space, their sum reproduces the full discrepancy. Omitting a band and rebuilding both estimators also changes the weights and physical fit. Omitting the lowest-k bin gave +648.29; across all nine one-bin omissions the refitted gaps ranged from +648.29 to +1,059.34. Southern-cap-only and northern-cap-only fits gave +585.01 and +950.71. None of these checks measures a sky effect.

All thirteen restricted designs retained rank ten. Using only the monopole increased the scaled condition number from 8.85 to 530.16 and the relaxed contrast's synthetic SD from 301.95 to 20,170.49. Its +3,953 refitted gap therefore provides little independent precision. Independent solver comparisons on the restricted fits agreed within 2.4×10⁻¹¹ in objective value. The localization motivates checking the two northern quadrupole measurements directly and testing the full diagnostic in independent mocks. It does not justify dropping these bins.

[Prespecified omission tests](influence-protocol.md) · [All 72 contributions](band-influence.csv) · [Refit conditions, scales and results](influence.json) · [Reproduction code](influence.py)
