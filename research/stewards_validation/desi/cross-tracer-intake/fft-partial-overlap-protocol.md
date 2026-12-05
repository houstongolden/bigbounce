# Partial random-catalog overlap on the public DESI QSO mock

This Pro Codex test uses only the existing checksum-pinned mock-1 QSO
northern low-latitude input. Keep the two disjoint alternating tracer
subsets, grid, multipoles and bins fixed. The two random catalogs retain
distinct subsets of the same release parent. In the partial case they share
one of four parent index classes. In the zero-overlap control they share
none. Rescale the second catalog's weights by a deterministic varying
factor. Reverse the second input order to rule out rowwise pairing. The
parent index serves as random identity only under this constructed control.
Future matched catalogs need source-supported identity.

Let each field be D − αR. Recombine the two fields directly using a merged
random catalog with weights α_A w_A + α_B w_B on coincident objects. Compare
the raw parent and the sum of AA, BB, AB and BA, before any window
normalization. The predicted cross shot-noise numerator is
α_A α_B times the sum of w_A w_B over shared identities, for each order.
Test the reconstructed parent monopole noise with a 10⁻¹² tolerance
relative to the parent numerator. Test raw and noise-corrected poles within
10⁻⁹ of each parent pole's peak. Report the uncorrected closure discrepancy,
the exact cross term, each window normalization and the zero-overlap result.
Verify that an ambiguous identity or mismatched shared position is
rejected. These are development checks on realized spectra. They do not
measure an ensemble mean, LRG–QSO response or survey covariance.
