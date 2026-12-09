# Can the 320-bank pilot estimate its own paint noise?

Split the original 20 paint banks per cap and mock into two independent
ten-bank batches. Each batch yields a North minus South contrast of paired
log SD ratios. With eight independent mocks, this leaves seven between-mock
and eight within-mock degrees of freedom. The 320-bank budget is unchanged.
The source correlations come from the hash-pinned previous sizing receipt
on public EZmock 1. No new mock data were read.

Under a balanced random-effects model with independent Gaussian batch errors
of common variance v and independent Gaussian mock effects of variance τ²,
the between-mock mean square has expectation v+2τ² and the within-mock mean
square has expectation v. Their ratio under the null is F(7,8). Under the
alternative its distribution is (1+2τ²/v)F(7,8). A common variance rescaling
cancels from the statistic. The two mean squares independently estimate
quantities under this model. [NIST variance-components derivation](https://www.itl.nist.gov/div898/handbook/prc/section4/prc44.htm)

Using the same cap correlations in the previous delta-method calculation,
the analytic power at τ=0.15 drops from 31.4% with assumed known variance to
**16.1%** with two independent batches. Under this replicated working model,
80% power starts at τ≈0.439. The two designs also use different log-ratio
estimators, since the replicated design averages estimates from shorter
batches. The change in power combines that split with estimating the noise.

Next, simulate the actual finite-batch log SD ratios under bivariate-normal
paint-bank draws using the exact centered covariance distribution.

| Scenario | Fraction rejected at nominal 5% |
| --- | ---: |
| Zero heterogeneity, common paint variance | 4.84% |
| τ=0.15, common paint variance | 13.88% |
| Zero heterogeneity, four mocks at ρ=0.60 and four at ρ=0.95 in both caps | 8.29% |

Each row uses 200,000 simulated experiments. Scaling every null contrast by
the square root of 1.5 preserved every rejection decision. Separately
generating the individual Gaussian bank rows reproduced the first two
rejection rates to within 0.005. These calculations check a small set of
specified models. The unequal-noise result exposes a failure of the pooled
F calibration under heterogeneous paint noise. Independent batches are still
worth retaining for measurement, but the current pilot should estimate
within-mock noise and its variation before selecting a heterogeneity test.
It does not justify spending on a GPU or treating an inconclusive pilot
as evidence of transfer.

```sh
python3 -B estimate-pilot-noise.py ../cross-mock-sizing/result.json
```
