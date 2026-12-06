# The exact angular kernel keeps both DESI quadrupoles negative

Two independent samples of 65,536 weighted catalogue pairs resolve
the sign of both tracer-order responses at the registered output
centroid 0.011056 h/Mpc. Both runs used the same released mock-1
southern QSO–LRG random masks, input k = 0.010213 h/Mpc, and 96³
line-of-sight estimator.

| Tracer first | Registered draw estimate | Approximate joint 95% interval | Independent draw estimate | Approximate joint 95% interval |
| --- | ---: | ---: | ---: | ---: |
| QSO | −0.545239 | [−0.547235, −0.543243] | −0.546523 | [−0.548492, −0.544555] |
| LRG | −0.494882 | [−0.496955, −0.492809] | −0.495227 | [−0.497302, −0.493152] |

Values are scaled by the peak absolute order-17 curve for each
channel. Each run's interval has Bonferroni-adjusted nominal 95%
joint coverage across its two quadrupoles using t intervals on 32
independent pair-sampling batch means. The uncertainty is conditional
on the masks and estimator. It excludes survey-to-survey covariance
and cosmological parameter uncertainty.

For a spatial pair separated by r, the uniform spherical mean of the
cosine-plus-sine kernel is exactly j₀(kr) = sin(kr)/(kr). The estimator
samples pairs with known probability proportional to the product of
their catalogue weights. An independently sampled pilot fixes the
coefficient of the order-17 response as a control variate. Its mean
comes from the separate full-catalogue calculation. Relative to raw
pair sampling, the registered run's adjusted variance estimates are
about 4,293× smaller for QSO first and 2,371× smaller for LRG first.
The raw receipt also contains a large-sample scaling diagnostic.
Extrapolating it to a handful of pairs does not establish coverage.
[Owen's control-variate derivation](https://artowen.su.domains/mc/Ch-var-basic.pdf)

The lookup uses seven real Fourier correlation tables on a half-cell
separation grid. It replaces the per-pair Fourier sum with a
contraction over the two interlaced TSC stencils. A preflight exposed a
tensor component-ordering mismatch. After correction and before
sampling, the reference Fourier sum and an independent dense repaint
agreed to within 4.89 × 10⁻¹⁵ relative error. Swapping the two tracers
preserved the monopole and exchanged the ordered quadrupoles.
Codex/Astra independently checked the normalization and recomputed the
registered estimates, intervals, and variance reductions from the
batch data.

The Pro ran the registered and independent calculations in 18.69
and 18.08 seconds, respectively, on one CPU rank. They use an analytic
angular kernel at one input radius and one output bin. The evidence for
this bin is stronger than agreement among finite angle grids because
the pair estimator targets the spherical mean directly. A radial
window, other bins and sky regions, observational inference, and
held-out mock validation remain separate gates.
