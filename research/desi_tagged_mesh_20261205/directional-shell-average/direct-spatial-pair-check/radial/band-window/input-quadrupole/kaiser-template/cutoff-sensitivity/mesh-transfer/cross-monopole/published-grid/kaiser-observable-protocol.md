# Published-grid and bin-width bridge for the development cross-monopole

Keep the same public development QSO–LRG mask, data-normalized random
weights, input spectrum, three model multipoles and paired draw seeds.
Contrast the original 9000 h⁻¹ Mpc box and 2×10⁻³ h/Mpc output
shells with the published DR1 geometry of 6000 h⁻¹ Mpc and 6 h⁻¹ Mpc
cells. Use three 1×10⁻³ h/Mpc output intervals containing the old
centroids: [0.009,0.010), [0.011,0.012), and [0.013,0.014).
Choose the new box center as midpoint of the aggregate point extrema,
with padding verified. For the source comparison use the archived
96³ grid, fixed original normalization and original masks. The changed
geometry and shell definitions are one joint intervention.

Do not allocate a 1000³ grid. Evaluate only selected Fourier modes
by a separable exact TSC assignment on the two interlaced phases.
Compare the sparse evaluator against the previous Fourier oracle
at 96³ and a manufactured dense FFT, including mode signs, at an
independent smaller mesh. Preserve conjugate-plane multiplicities
and each field's TSC compensation.

Use the original eight coarse point-control means with disjoint
pilot coefficients for the paired estimator change. Verify the
sampled old leakage against its archived batches before applying the
new geometry. For both input cutoffs (0.020 and 0.080 h/Mpc), report
window leakage P2+P4 and its paired difference over the six cells.
These intervals capture random pair integration, not survey
covariance. The published survey uses different catalogs, random
depth and radial and angular integral constraints.
