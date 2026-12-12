# Adversarial review of the December 11 drafts

Two fresh Codex Astra contexts separately reviewed the axial and cubic manuscripts at 8f5ba93f99. Claude Code Sonnet 5.5 inspected the complete TeX of both drafts in one text-only session on Pro. The steward checked objections against the code and ran the numerical comparisons below. This is internal model review. It does not establish external replication, publication priority or author acceptance.

## Axial

- **Verified.** The observable and the normalization change were missing. Section V now states the normal expansion on either surface. For entry row E and exit row O, the determinant is the response per coefficient of (−E₂,E₁), whose length need not be one. Fixing unit curvature gives (1,−E₁/E₂) and response −det(E,O)/E₂.
- **Falsified proposed correction.** Dividing by E₁ instead would fix a different coordinate. In the [MPFR calculation](https://github.com/houstongolden/bigbounce/blob/8a2f8f25c8fc4d68ac7bdcfdccf071020a7d0d60/research/stewards_validation/axial-expansion-bracket/MPFR.md), shifted momentum is u−Δζ. At fixed ζ its derivative with respect to the second entry coordinate is w. The positive entry coefficient checked in the code is therefore −E₂/w. The determinant roots and their reported ordering are unchanged.
- **Verified ambiguity.** All clocks use the same background field event to normalize r. Entry and exit perturbations of the surfaces differ. The four sampled wavenumbers apply to the baseline transfer matrices, while the separate matched-clock argument uses a continuous band.

## Cubic

- **Verified.** The difference between the two background protocols was larger than the quoted solver discrepancy at fixed background. With the same selected wave, units and integrator settings for each pair, the carried value shifted by about 2.9 × 10⁻¹². The [directly evolved difference](background-check.txt) remained 4.7071 × 10⁻¹⁰ to the displayed precision under both backgrounds and both solvers. Do not subtract values across backgrounds to estimate this effect.
- **Verified ambiguities.** Higher orders vanish on the early slice in the rotated reference family. The slope uses background proper time at fixed normalized phase. The manuscript defines the averaging measure, tensor rematch and readout explicitly. A derivative along a perturbed normal would be a different test.
- **Tested alternative explanation.** The sign reversal might have been produced solely by the denominator of Q. In the [two uninterrupted solver orders](early_paths.txt), the two individual norm derivatives are positive for either endpoint. The derivative of the absolute separation is −4.584 × 10⁻⁷ for kinetic matching and +2.376 × 10⁻⁶ for expansion matching. Division by the carried norm is unnecessary for the sign contrast. The result still depends on the phase, preparation, measurement window and scaling.

- **Readout sensitivity after the draft freeze.** The [metric test](METRIC.md) makes both ratio derivatives positive with a 0.03 cross-term, or both negative with slope weight three. The absolute gap derivatives retain opposite signs for both changes. The [updated draft](AUTHOR-REVIEW.md) distinguishes the centered average from an earlier-only window. The latter reverses the kinetic gap derivative near width 0.004192.

## Remaining challenges

A separate research group should reconstruct the response independently, check the axial contraction and compare the clock conventions with actual physical preparation mechanisms. No finite-amplitude or observational claim follows from the derivative. The two compiled review copies retain their review markers.
