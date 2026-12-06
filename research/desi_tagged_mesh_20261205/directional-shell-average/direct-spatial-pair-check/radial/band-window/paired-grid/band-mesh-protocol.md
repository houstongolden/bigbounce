# Finite-band paired-grid comparison

Use the released mock-1 southern QSO–LRG mask, the same physical
pair positions/weights, fixed channel peaks, native normalization,
volume-weighted analytic band kernels and two-subgrid endpoint-LOS
estimator as the archived finite-band result. Compare 96³ and
128³ with the same output Fourier modes and centroids. Include input
band indices 3, 4, 9 and 10 of the archived result, and output
indices 3, 4 and 5, all zero based. These inputs are the adjacent wider
[.008,.010] and [.010,.012] bands and the two registered narrow bands.

Use fresh seed 20261205679, 8,192 pilot pairs and 32 validation
batches of 4,096 pairs. The primary four fine-mesh signs are at output
index 4 and input indices 9 and 10 for the two ordered quadrupoles.
Report approximate joint 95% Bonferroni–t intervals for that family
and, separately, for all 24 fine-mesh quadrupoles in this comparison.
Report a separate 24-cell simultaneous interval family for the
128³-minus-96³ differences and preserve the full joint batch
covariance. An interval crossing zero does not establish equivalence.

Evaluate the same pairs on both meshes. Fit disjoint-pilot coefficients
for the 96³ response and the paired change using the existing four 96³
point-angular control expectations. Reconstruct the fine-mesh
response from both adjusted components within every batch. Verify
the new lookup against sparse Fourier sums and independent dense
cosine-plus-sine repaint on weighted synthetic catalogues before
inferring the real-mask band response. Verify a single-direction
full-mask repaint against the archived 128³ record to check the
mask binding and normalization. This is one mesh refinement of one
mask and does not establish a continuum-grid limit or a holdout.
