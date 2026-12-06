# Observed redshift selection as a fixed-weight mock reference

Use only already checksum-bound public DESI dark v1 FFA mock 1, index 0.
Keep the observed angular rows, regional split, weights, data catalogues,
alpha sums, Fourier lattice and nine shells from the previous 96³
paired placement replay. Use eight draw pairs with independent streams
across tracers and reuse the same row uniform across radial models.

The observed curves are the four DR1 observational iron v1.5 cap n(z)
files. This external source contains no selected mock1 donor redshifts.
Use Nbin as its weighted count mass. Verify Nbin = n(z) × Vol_bin. The
external reference reweights Nbin by the simple cap-density FKP factor
1/(1+P0 n(z)), with P0 = 6000 for QSO and 10000 for LRG. This uses an
effective completeness of one and approximates the radial weighting
only. A third arm uses Nbin alone to test sensitivity to that choice.
The comparison curve pools the native cap's original combined-weight
mock1 histogram for both latitude regions. Retain the receiving
individual row's existing combined weight in all arms. The external
curve is an estimate of the desired weighted marginal, not a second
per-row application of FKP.

All curves use the same 0.005 grid and Gaussian smoothing of sigma 0.02
with reflection at the 0.8 and 1.1 boundaries, then normalize on the
overlap. Observed counts are rebinned by overlap length under uniform
within-bin mass. Each new redshift is sampled with linear conditional
interpolation within its probability bin. The sky footprint and
row-level weights remain conditional on the released mock. The pooled
cap curve omits any true within-cap variation by latitude or stratum.

Use seed 2026120615 and eight draws per region. Report RMS, signed means
and common-draw paired contrasts, all in units of the regional native
peak. At each estimated peak print the shell and distinguish comparing
peaks across arms from evaluating the same shell. Close each perturbation
into QSO-only, LRG-only and interaction and require the native baseline
and scale to agree to 1e-9 of the regional peak. Archive curve input
hashes, radial masses, transfer estimates and all paired shell values.
The result is a fixed-weight response experiment in one mock. The
collaboration's independently generated, matching selection catalogues
and mock ensemble are still needed for a survey RIC correction.
