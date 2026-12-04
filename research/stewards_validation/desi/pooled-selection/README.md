# Latitude normalization and radial selection

## Frozen design

Use only public observed DR1 v1.5 QSO random index 0. In each cap read 16 blocks of 256 rows centered on equal-count strata of the FITS table. These deterministic blocks diagnose sampled geometry only. Select 0.8 < z < 2.1, split at |Galactic b| > 40 degrees, and use WEIGHT × WEIGHT_FKP. Divide the redshift interval into six equal widths.

Compare simultaneous weighted least squares with two latitude intercepts plus shared shell offsets against a separate intercept for every latitude × shell cell. Probe a common wave and the same wave times a latitude contrast standardized to zero weighted mean and unit weighted variance. Report the 2 × 2 residual Gram matrix, with diagonal entries giving fractions of original squared norm retained. Use q = 0, 0.002 and 0.005 h/Mpc, with radial and Cartesian x phases, the latter in equatorial coordinates. Use flat LCDM distances with Ωm = 0.315. Check projection against explicit least squares and nesting against positive semidefiniteness. Repeat with alternating blocks to show sampling sensitivity. These are deterministic mode responses on random positions. Survey likelihoods, density fields and estimator windows require additional inputs.
