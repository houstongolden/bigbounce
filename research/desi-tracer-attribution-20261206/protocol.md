# Tracer attribution of the balanced DESI cross-power interaction

Use the archived balanced public mock1 index-zero experiment, with the
same input rows, native alpha, assigned weights, probability quantiles,
targets, conditional tables, 96-cube geometry and nine Fourier shells.
Both caps and both Galactic latitude regions are included. No held-out
catalogues or new simulations are used.

Independently enable the group-dependent redshift placement for QSO and
LRG, under each redshift target. For each draw and shell, write
P(t,a,b) for the cross-power with target t, QSO setting a and LRG
setting b. A setting of 0 uses its cap-wide curve and 1 uses the
conditional group CDF. Define E_ab=P(DR1,a,b)-P(mock,a,b). Compare:

- The QSO-only change E_10-E_00.
- The LRG-only change E_01-E_00.
- Their interaction E_11-E_10-E_01+E_00.
- The original joint change E_11-E_00.

Verify the mixed second difference independently as the cross product
of the difference between the two final QSO Fourier fields and the
difference between the two final LRG fields, separately in both
targets. Apply the same compensated shell estimator and subtract the
mock target result from the DR1 target result. Verify that the previous
both-factorized and both-conditioned arm quantities and all quantile
fingerprints replay to numerical tolerance.

Use eight paired draws and report shell means and Monte Carlo standard
errors in percentage points of the native regional peak. The
prespecified comparison is the fraction of the joint change explained
by LRG alone in SGC low at k=0.007090285099937927 h/Mpc, starting from
the both-factorized arm. Retention requires a same-sign fraction of
at least 75%. Report the QSO-only term and the joint term either way.
This definition differs from the original comparison with native
randoms and isolates which tracer's assigned group dependence matters
for this estimator under the two chosen targets. It does not establish
how a real survey selection effect would arise.
