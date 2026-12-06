# Planck–ACT Gaussian summary sensitivity

Use the published Planck PR4 alternatives and one fixed ACT DR6 row. The
Planck variants overlap in sky and data. Run each as a separate substitution
and never stack them. The first row must reproduce the BigBounce historical
diagonal inverse-variance estimate. The ACT within-array optics prior is
already included in ACT's quoted error. The new cross-experiment correlation
rho is a different variable. Use rho in [0, 0.5] and additional shared additive
angle b with absolute bound B in [0, 0.1] degrees as hypothetical sensitivity
axes. Neither axis is inferred from these summaries.

Freeze the historical weights when changing cross-experiment covariance.
Within each Planck variant, set weights from the marginal variances in that
variant before applying the sensitivity axes. Under the Gaussian summary
model the weighted estimate m has mean beta+b and standard deviation s(rho).
Report the conservative two-sided 95% interval for beta, including unknown b
and rho, by taking the largest s in the declared correlation interval and
expanding each end by B. Report (m-B)/s, clipped at zero for a positive
null-rejection direction, as a descriptive worst-case standardized margin.
For the 3-sigma margin, report the largest nonnegative B allowed if one
exists. This is a summary-model requirement for external calibration.

Separately optimize generalized least-squares weights at fixed rho and
report their switch to a negative Planck weight. A deliberately near-singular
mathematical counterexample tests whether zero correlation upper-bounds the
standardized significance after weights are optimized over the whole covariance
family. It does not assert that the near-singular covariance occurs on the sky.

For fixed beta=0 and beta=0.27, profile the additive b separately within
the chosen common bound under each hypothesis. Report the fixed-point profile
likelihood ratio. This diagnostic does not assign any model prior, include the
ALP parameter volume, or compare bounce and inflation. With no external common
angle restriction both fixed beta values fit the weighted mean equally well.
