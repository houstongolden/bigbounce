# Sensitivity of the input P2 column to its sight line

Use the released DESI mock-1 southern low mask, the two preregistered
narrow input bands, all nine output bins, native pair weights, fixed
channel reference peaks, and unchanged 96³ interlaced estimator.
Hold the two ordered output P2 definitions fixed.

Compare these three input-only quadrupole kernels with a common
volume-weighted spherical Bessel factor and common catalogue draws.

- Symmetric endpoints use the average of the two endpoint Legendre
  polynomials from the published development construction.
- Physical midpoint uses the unit vector parallel to x_Q + x_L.
- Angular bisector uses the unit vector parallel to xhat_Q + xhat_L.

Require no undefined sight line in used pairs. Coincident pairs have
zero input P2 kernel. Verify rotation and swap invariance, equality of
midpoint and bisector at equal radii, and identity of all three for
same-direction collinear catalogue objects. Verify the input angular
kernel against an independent high-order angular quadrature.

Fit from a fresh disjoint 8,192-pair pilot with seed 20261205682
using the eight existing deterministic coarse point controls. Use
32 shared validation batches of 4,096 pairs. Estimate the baseline and
paired changes for midpoint and bisector and add within every batch
for absolute intervals. Also report midpoint-minus-bisector with
its paired uncertainty. Use three separate interval families:
108 quadrupole absolute signs, 108 quadrupole paired sight-line
differences, and 12 registered cancellation ratios. For the ratios,
reuse the independent P0 column and invert the same quadratic
confidence inequality as the earlier P2 input study with the
appropriate Bonferroni t multiplier. Do not interpret an unresolved
difference as equivalence. No new catalogue realization, anisotropic
output-estimator geometry, or survey likelihood is evaluated.
