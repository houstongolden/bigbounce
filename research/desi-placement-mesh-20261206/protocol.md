# Paired mesh transfer of the DESI radial placement test

Reuse only the exposed, checksum-pinned public DESI DR1 dark EZmock FFA
mock 1 LRG/QSO index-0 catalogues. Preserve the frozen catalog selection,
two tracers, four cap/latitude regions, 9000 h⁻¹ Mpc box, interlaced TSC,
nine output bins and eight exact permutation seeds from the 96³ study.
In each region paint 96³, 128³ and 192³ in sequence. The larger meshes
change assignment resolution while keeping the same physical Fourier
modes and regional geometry. Use one MPI rank and one BLAS thread.

Compare native, unperturbed QSO-first raw monopoles at all resolutions.
Require agreement of the independent field product to 1e−9 of each
native peak and replay all original baseline and shift cells at 96³ to
1e−9 of the original regional peak. Confirm exact mode counts and matching
bin centers. Hash the little-endian index permutations by draw and
tracer, and require identical fingerprints across meshes. Keep the
same alpha and store the original native normalization as metadata.

Divide every shift and paired mesh difference by the original 96³
regional raw peak. Report maximum absolute shift and peak binwise
RMS for each mesh, and largest paired shift differences for 128³ minus
96³, 192³ minus 128³, and 192³ minus 96³. Label a cell practically stable
when the paired difference is within 0.5 percentage points of the
original peak. Count cells out of 4 regions × 9 bins × 8 draws. Report
the interaction separately and show each scheme's curves on a common
scale. This fixed threshold is a numerical comparison, not a statistical
confidence interval. The sample still cannot calibrate an unshuffled
counterfactual or an ensemble covariance.
