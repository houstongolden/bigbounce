# DESI sky–redshift dependence at fixed cap marginals

Single writer on the Pro. Use only the same public DESI DR1 mock1 index-zero
catalogues as the external radial reference. No held-out realizations.

Compare four arms defined by two cap-wide weighted redshift targets and two
assignments. The targets are the same-mock pooled curve and the DR1
observational FKP-weighted curve from the previous experiment. The assignments
are cap-factorized sampling and conditioning on (latitude split, PHOTSYS,
NTILE). Retain exact NTILE as in the prior placement experiment. Keep each
released row's angle and WEIGHT × WEIGHT_FKP and the normalization fixed.
Use the previous nine shells, mesh 96 and all eight prior uniform streams.
Replay and verify the native spectrum and hash each prior uniform stream.
Reuse the prior factorized arm measurements, with immutable source hashes.

Build a weighted redshift histogram for each group. Smooth at sigma 0.02
using the previous 0.005 bins and reflecting edges. Shrink each conditional
distribution toward the pooled mock curve by 250 effective rows, using
the Kish effective sample size. Supply a positive starting matrix. Fit
it by alternate row and column scaling to each target. Preserve the
weighted row masses and the specified cap-wide redshift column masses
to 5e-13 absolute; test the preservation of log cross-ratios. Groups
with exactly zero total weight get the cap target and carry no fitted mass.

The primary estimand in each shell is (external − mock) conditioned minus
(external − mock) factorized, normalized to the original regional peak.
Report all shell means and die-roll uncertainties, RMS across the nine
shell means and the largest signed interaction per region. Report measured
finite-draw cap-wide radial deviations separately from fitted population
marginals. Recompute group tables and cross-spectra for the conditioned arms.
The analysis is conditional on one public shuffled mock and an empirical
selection proxy. Group shapes can retain clustering. The published
independent-random RIC calibration and a survey covariance are separate
experiments.
