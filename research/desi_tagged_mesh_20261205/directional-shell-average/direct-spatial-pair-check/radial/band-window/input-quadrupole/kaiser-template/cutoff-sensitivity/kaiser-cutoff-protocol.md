# Sensitivity to the upper input-wavenumber cutoff

Use the same released development mock, 96³ assignment, two output sight
lines, fixed-redshift cross-Kaiser coefficients, and three output bins
as the archived physical template. Keep the previously published
development calculation fixed and reuse its pilot and validation
pair seed to pair the new tail with the original raw batches. No
reserved mock enters this test.

Extend the linear spectrum with disjoint bands [0.020,0.030],
[0.030,0.040], [0.040,0.060], and [0.060,0.080] h/Mpc. Normalize
each band internally by its integral of k²P_m. Report cumulative
responses at the four new cutoffs using the **original** 0.002–0.020
integrated input mass as denominator. Also report values normalized
to each cutoff's total mass for scale comparison. Estimate paired
changes against the original result. Compute simultaneous 95% Student
intervals within the 24 cumulative totals and separately within 24
paired differences. Use the same pair draws for both geometries.

Values above the grid-axis Nyquist wavenumber pass through the fixed
coarse assignment and interlacing operator. This experiment measures
cutoff sensitivity of that operator, including possible aliasing.
It does not establish a continuum or survey prediction. A wide-angle
or nonlinear model and mesh convergence remain distinct tests.
