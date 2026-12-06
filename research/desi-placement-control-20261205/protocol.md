# Conditional radial placement in public DESI mock 1

Use the checksum-pinned public DESI DR1 EZmock dark v1 FFA mock1 only.
Audit official index-1 random file prefixes in all four tracer/cap
combinations, without treating prefix hashes as file checksums or
prefix samples as full catalogues. Inspect TARGETID_DATA and compare
exact stored Z against the same tracer's checked two-cap data files.

For the numerical control use the complete, checked index-0 pairs.
Retain the released sky positions, source data, tracer and region
definitions. Select 0.8 < z < 1.1 and split each cap at |b|=40°. Independently
permute the paired stored random Z and WEIGHT × WEIGHT_FKP values
within each receiving (tracer, cap, latitude band, PHOTSYS, NTILE)
group. This leaves the exact radial and weight distribution of each
group intact, and isolates sensitivity to where the radial tuples are
placed on the same angular sample. Draw eight permutations with
prospectively fixed seeds derived from 20261206 per region and tracer.

Use native interlaced TSC on the 96³ cube of side 9000 h⁻¹ Mpc and
the existing 0.002 h/Mpc bins. Freeze the archived regional native
normalization, retain raw cross-monopoles, and measure baseline,
LRG-only, QSO-only, and both permutations. Separate the exact change
into the two first-order terms and their interaction. Require closure
to 1e−10 of the baseline peak. Report raw shifts relative to each
region's baseline peak, and across-draw RMS and the maximum absolute
shift for every bin. The archived baseline should agree within 1e−9
of the peak and share the same shell mode counts.

This experiment uses already shuffled radial tuples in one realization.
It measures conditional placement variability and an algebraic interaction,
not the survey radial integral constraint or its mock covariance.
