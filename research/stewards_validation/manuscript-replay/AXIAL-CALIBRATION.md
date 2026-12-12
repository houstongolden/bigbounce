# Which calibration reproduces the six clock roots?

Use the calibrated interval in Section II.D for the clock calculation. The baseline transfer matrices and the clock comparison were prepared separately. Their incoming shear fractions both display as 1%, but substituting the baseline seed changes the final printed digit of two roots.

| Correction and clock | Calibrated result | Baseline seed reused |
|---|---:|---:|
| Mixed, elapsed | 0.409808 | 0.409808 |
| Mixed, kinetic | 0.433156 | 0.433156 |
| Mixed, field | 0.455998 | 0.455999 |
| Cubic, elapsed | 0.350791 | 0.350791 |
| Cubic, kinetic | 0.366931 | 0.366931 |
| Cubic, field | 0.382334 | 0.382335 |

The first column is supported by the [interval result](../axial-expansion-bracket/MPFR.md). The second column is a floating-point counterfactual. Both use the same endpoint definitions. This is a rounding effect within a small shift. No clock ordering changes in this comparison.

## Separating trajectory error from seed selection

[Constraint solver](axial_calibration.py) evolves only the mean Hubble rate H and shear s in field time. At each call it solves the background lapse constraint for positive y. With X = y²/2, the equation is

    (1−g)X + 15X² + 0.009 H y³ + V = 3(H²−s²).

Initialize from the large positive solution without the cubic term and take four Newton updates at fixed H and s. The code checks the sign of the velocity derivative and records the largest normalized residual on 2,001 samples. Calibration uses s²/(H²−s²) at entry. This avoids evaluating a nearly cancelling sum for the matter density. A six-column shoot uses the shifted momentum equations and the same clock definitions as the interval calculation.

The [stress test](axial-calibration.txt) finds a bounce seed of 1.7725099365124973 × 10⁻⁶. This binary64 estimate is close to the interval midpoint 1.7725099365127051 × 10⁻⁶ but outside its very narrow certified box. All six numerical root estimates fall within the corresponding MPFR output intervals. Only the interval calculation supplies rigorous bounds. Holding the numerical seed fixed and evolving y instead gives the following maximum absolute root changes.

| Background relative tolerance | Sampled normalized constraint residual | Maximum change |
|---:|---:|---:|
| 2 × 10⁻⁸ | 2.94 × 10⁻⁵ | 1.84 × 10⁻⁶ |
| 2 × 10⁻¹⁰ | 2.65 × 10⁻⁷ | 9.34 × 10⁻⁹ |
| 2 × 10⁻¹² | 1.18 × 10⁻⁸ | 1.03 × 10⁻⁹ |
| 2 × 10⁻¹³ | 1.05 × 10⁻⁹ | 8.92 × 10⁻¹¹ |

The [baseline replay](calibration-replay.txt) recovers the actual normalized residual 1.32637 × 10⁻⁸ and seed 1.7725104203235656 × 10⁻⁶ from the frozen code. Reimposing the constraint at that seed gives an entry fraction 0.01000000551364. Switching only the seed in the constraint solver shifts the six roots by up to 1.245 × 10⁻⁷. At that same seed, the tighter baseline integration differs from the projected values by less than 6.5 × 10⁻¹¹. The dominant discrepancy follows the input calibration. A normalized lapse residual is not an additive error on the dimensional exit response.

## Changing the model input

Recalibrating the incoming fraction to 0.009, 0.0099, 0.0101 and 0.011 preserves the ordering at the sampled points. The mixed field root moves from 0.432812 to 0.478020 across the extremes. See the [small-shear calculation](SHEAR-LIMIT.md) for the local scaling. None of these variations is a measured cosmological uncertainty.

    python -B axial_calibration.py
    bash calibration_replay.sh "$HOME/Code/axial-calibration-fresh"

Run from this directory in a full checkout. The shell command extracts the baseline from 7a283bbc. Use the Python dependencies in the [review guide](REVIEW-KIT.md).
