# Radial placement sensitivity in public DESI mock 1

Keep the established 96³ physical lattice, nine shells, four cap/latitude regions,
eight seed pairs, and public dark v1 FFA mock 1 index 0. Freeze the statistic
before measurement. Within each angular stratum, compare swapping existing
(Z, WEIGHT × WEIGHT_FKP) tuples over the entire overlap versus within nested
redshift cells of width 0.05 and 0.0125, anchored at z = 0.8. Derive each
restricted draw by filtering the original broad donor permutation, retaining
the donor order inside each refined stratum. Reuse the archived broad results.

Measure cellwise RMS across draws and report each region's peak binwise RMS
and the reduction at the broad arm's fixed peak-RMS shell. Also report maxima
and paired components. The half-point threshold from the mesh experiment was
a numerical criterion and gives no physical detection threshold here.
Report median and 95th percentile comoving moves per tracer and arm, including
tuples with zero move. Require exact conservation of tuple assignments,
radial-cell membership, original angular strata, and broad permutation hashes.
Require the mesh baseline and decomposition to close within their established
numerical tolerances. A single realization yields sensitivity under these
specific restrictions. The method never generates data-independent redshifts.
