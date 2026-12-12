# Does the tuned axial mode fit an acoustic cycle inside the calculation?

**No.** On the calibrated positive-shear box, neither wave that cancels the instantaneous lapse accumulates even 0.000018 radians of principal acoustic phase between the two internal g = 1 slices. These are long waves relative to the propagation interval. The finite transfer problem accepts classical initial data, but this interval alone supplies no many-cycle acoustic preparation for those modes. A vacuum choice or physical source would require further input.

## Which phase?

Use the [review draft](axial-readout.pdf) notation, Q at the axial D crossing and q(t) the squared physical wave number. For D ≠ 0, substitute

    α = (ζ̇ − Δζ)/D,    u = Cα/D + Jζ/D,    ξ = u + ζ̇ − Bα

into the momentum equation. Multiply by D²/C to set the acceleration coefficient to one. Using q̇ = −2ℓq, Δ̇ = −3HΔ and 3H − 2ℓ + 2Δ = ℓ gives the coefficient of qζ,

    c² = [D(Ġ + ℓG − FD) − GḊ]/C.

This coefficient extends continuously at the crossing. The eliminated lower-order terms need not be regular there. Continue states with the first-order equations. Define the dimensionless principal phase as the integral of c√q over background proper time, with c positive. It measures wavelength relative to acoustic propagation distance. It is **not** a measured phase of a solution, an adiabatic parameter, a count of curvature zero crossings or the frequency of a canonically rescaled oscillator.

| Correction | Entry √q / abs(H) | Principal phase enclosure | Central quadrature |
| --- | --- | --- | --- |
| Cubic | (0.1804, 0.1816) | (7.21, 7.96) × 10⁻⁶ | 7.58573 × 10⁻⁶ |
| Mixed | (0.7328, 0.7489) | (1.46, 1.71) × 10⁻⁵ | 1.58425 × 10⁻⁵ |

Entry ratios use the entry Hubble magnitude. No claim about staying outside a Hubble radius follows, since H passes through zero. Positivity here tests the axial principal coefficient only. It does not cure a perpendicular instability.

## Checks

[Interval harness](axial_phase.sh) · [Guard](axial_phase.cpp) · [Output](axial-phase.txt) · [Symbolic elimination and numerical integration](phase_crosscheck.py) · [Cross-check output](phase-crosscheck.txt)

Run `bash axial_phase.sh phase-build` with a fresh output directory and the [interval dependencies](ANGLE-CERTIFICATE.md), then `python -B phase_crosscheck.py` with the [proper-time dependencies](PROPER-REPLAY.md). The MPFR calculation uses the same calibrated seed interval and field endpoints as the [instantaneous check](LAPSE-RESPONSE.md). The harness inserts a test on the full Picard tube and accumulates increments only after the Taylor remainder test passes. On each accepted step it encloses the duration by |dφ|/y and the acoustic length by c|dφ|/y. Both c² values stay positive. Every possible D crossing has positive derivative and negative G for each correction. Endpoint signs give existence and uniqueness. The hull of 9s²/(−G) on crossing tubes bounds Q.

The code verifies |ℓ| < 0.001 throughout. Thus √q everywhere lies in √Q times exp([−1,1] × 0.001 × total duration). Multiplying that enclosure by acoustic length bounds the phase without assuming statistical independence. An exploratory pass used wider Q bounds. Requiring the previously established Q brackets gave 1,170 backward and 1,920 forward accepted steps. The displayed bounds round the output outward.

The second calculation differentiates the momentum substitution symbolically, detects omission of Ġ and integrates with actual longitudinal redshift on the central background. Both checks use the same underlying model. Neither demonstrates external matching, a physical preparation mechanism or a detector response.

[Full branch and tensor zero-count bounds](BRANCH-PHASE.md) extend the diagnostic across the earlier turnaround and compare both manuscripts.
