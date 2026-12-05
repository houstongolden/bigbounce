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
