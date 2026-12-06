# Balanced redshift draws for the DESI mock1 interaction

Use only the same public mock1 index-zero rows, two external and mock
targets, fitted tables, sky groups, weights, regional normalization,
96-cube mesh and nine shells as the previous angular–redshift run.

Within every positive-weight group and for each independent tracer/draw,
randomly permute the rows. Partition the unit interval by the normalized
row weights in that order. Draw one uniform variate in each interval and
assign it to its row. Reuse those probability coordinates across all four
arms. A factorized arm applies the cap-wide target within every group.
A conditioned arm applies the prior fitted group-specific target. Zero
weight groups can sample arbitrary independent uniforms because they
contribute zero to the estimator. Keep all original sky positions and
weights attached to their rows. Use eight fresh recorded draw streams,
paired within this experiment and independent across tracers.

For any CDF threshold in a group at most one positive-weight interval can
contribute error. The group cumulative discrepancy is at most its
maximum normalized row weight. At every cap-wide threshold the combined
bound is the sum of group maximum row weights divided by total cap
weight. Add the fitted marginal error when comparing with the exact
target. Conditional on the row order, every weighted group histogram bin
is unbiased because the sum of weighted probabilities equals its target
mass. Finite assignment-induced spatial correlations and row-specific
probabilities can differ from the prior IID design. This is a robustness
check of its measured spectral interaction, with no mock-to-mock error.

Prespecified primary check. Retain the sign and at least 75% of the
previous SGC low-latitude interaction at k=0.007090285099937927 h/Mpc,
with a minimum 20× reduction in the largest cap-wide redshift histogram
total variation over the same arms, caps and tracers. If either check
fails, report both results. Report all shell means, draw standard errors,
the nine-shell RMS and the max cumulative discrepancy and TV bounds.
The run can constrain the role of sampling imbalance in this one
realization. Real survey calibration needs independent randoms and mocks.
