# Input anisotropy in the DESI development cross-monopole

The published DR1 LRG×QSO likelihood uses the cross-monopole. On the
same southern low-latitude development mask, combine the fixed input
Kaiser P0, P2 and P4 through the **output monopole**. Preserve the
development mask, fixed redshift, pair midpoint input directions,
original input-mass normalization, three output bins and the 9000
h⁻¹ Mpc box. Use 96³ and 256³ with the same random catalogue pairs.
Retain individual multipole contributions for the broadband cutoffs
0.020 and 0.080 h/Mpc and the two prior registered narrow bands.

Estimate the combined P2+P4 change from the input-P0-only result.
Use approximate simultaneous 95% intervals over the 24 changes
(two meshes, four input constructions, three output bins), with
shared batches and a disjoint control-variate pilot. Separately verify
the expected structure of the monopole projection in a direct sparse
Fourier oracle and compare the mesh shifts in leakage using same-pair
differences. Keep inference conditional on the fixed template and this
mask. A model comparison on the published likelihood requires the
published estimator, integral constraints, and real covariance.
