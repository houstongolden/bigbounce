# Latitude normalization and radial selection

## Frozen design

Use only public observed DR1 v1.5 QSO random index 0. In each cap read 16 blocks of 256 rows centered on equal-count strata of the FITS table. These deterministic blocks diagnose sampled geometry only. Select 0.8 < z < 2.1, split at |Galactic b| > 40 degrees, and use WEIGHT × WEIGHT_FKP. Divide the redshift interval into six equal widths.

Compare simultaneous weighted least squares with two latitude intercepts plus shared shell offsets against a separate intercept for every latitude × shell cell. Probe a common wave and the same wave times a latitude contrast standardized to zero weighted mean and unit weighted variance. Report the 2 × 2 residual Gram matrix, with diagonal entries giving fractions of original squared norm retained. Use q = 0, 0.002 and 0.005 h/Mpc, with radial and Cartesian x phases, the latter in equatorial coordinates. Use flat LCDM distances with Ωm = 0.315. Check projection against explicit least squares and nesting against positive semidefiniteness. Repeat with alternating blocks to show sampling sensitivity. These are deterministic mode responses on random positions. Survey likelihoods, density fields and estimator windows require additional inputs.

## Measured response

The server returned 983,296 FITS bytes across the two headers and 32 row blocks. Of 4,096 sampled rows per cap, 2,869 NGC and 2,889 SGC passed the redshift cut. At q = 0 both designs removed both waves to numerical precision. The following entries are fractions of weighted squared norm retained at q = 0.002 h/Mpc.

| Cap and wave | Pooled common | Separate common | Pooled contrast | Separate contrast |
|---|---:|---:|---:|---:|
| NGC radial | .026 | .026 | .582 | .026 |
| SGC radial | .027 | .027 | .592 | .025 |
| NGC Cartesian x | .917 | .915 | .974 | .930 |
| SGC Cartesian x | .481 | .435 | .755 | .650 |

Shared shell offsets allow differential radial fluctuations to survive. Whether those fluctuations carry signal or differential selection error requires an independent physical selection model. Cartesian transfer depends visibly on the sampled sky blocks, especially in SGC. The separate alternating-block SGC Cartesian contrast responses span .403–.572, compared with .650 on the union, where the fit and latitude standardization are recomputed. These subsample differences do not give sampling confidence intervals.

Run `python measure.py > reproduced.json` with NumPy and Astropy. The receipt includes SHA-256 of each exact byte range, all bin counts, q = 0.005 results and the off-diagonal complex responses. Each calculation independently compares Gram subtraction against direct least-squares residuals and checks that the additional separate-shell projection can only remove squared norm.
