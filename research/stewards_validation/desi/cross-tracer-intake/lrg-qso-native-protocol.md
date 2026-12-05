# DESI mock 1 paired LRG–QSO native spectra

Scope is the public EZmock dark v1 FFA development realization mock1 only. Verify both tracers and their index-0 randoms against the official per-directory SHA-256 list before reading FITS rows. Preserve cap, tracer and random-index identity. Use 0.8<z<1.1 and |Galactic b|=40° for the original four regions. Use the same FKP factors, distance convention, native FFT settings and k bins as the previous QSO Fourier checks.

Inspect native 64-bit object IDs and coordinates before assigning any cross shot-noise term. Report coincident positions, same angle with shifted redshifts, and conflicting directions separately. Keep finite-separation terms out of the white correction. Neither random overlap nor shots with shared identities establish independence of the two tracers.

For each region measure QSO and LRG auto multipoles and both orderings of the LRG–QSO cross on the 96³ mesh, with a 128³ northern low-latitude refinement. Save real and imaginary raw products, mode counts, normalizations, native shot-noise metadata and the measured coincident-position correction in a replay receipt. Compare the two raw monopoles with tolerance 1e−9 times their largest magnitude across the selected bins. Report the first-point line-of-sight quadrupoles separately. Interpret mesh sensitivity as a finite numerical control rather than as error bars or a convergence theorem.

This is one demonstration realization. It estimates neither the matched ensemble covariance nor the regional contrast sensitivity. Each tracer window must be carried into a later likelihood analysis. Do not open a held-out or reserved realization as part of this check.
