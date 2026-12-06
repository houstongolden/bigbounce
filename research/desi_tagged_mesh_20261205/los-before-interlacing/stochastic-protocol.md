# Stochastic closure for eight Cartesian wave components

Pro writer. Fix the SGC low 96³ public mock-1 mask, 96³ normalization,
existing four directions, and their separate sine/cosine components.
Build the bilinear cross-response tensor at those eight basis vectors
for QSO-first and LRG-first, keeping one monopole and both quadrupoles.
Verify each sine-plus-cosine diagonal response against the dense-wave
archive. For each fixed scenario repaint the first random realization
at both object catalogues and verify its predicted binned cross-power.

Both tracers have independent, unit-variance Gaussian components
marginally. Only matching components across tracers correlate.
Use two cross-correlation amplitudes for the first two and last two
waves. Prespecify (0,0), (.35,.65), and (-.35,.45). Use independent
NumPy child seeds from SeedSequence(20261205601), each with 2048 batches
of 64 independent draws. Assemble one linear unbiased GLS projection
from the noiseless response and the analytic null covariance. Normalize
the 27 outputs by their null standard deviations and retain covariance
eigenvalues above 1e-10 times the largest.

Report recovery biases in Monte Carlo SE units, covariance agreement
against the Gaussian fourth-moment prediction, marginal 95% t coverage
with separate batch-estimated standard deviations, and joint Bonferroni
coverage. Flag bias above four Monte Carlo SEs, relative covariance
Frobenius difference above 2%, or marginal coverage outside [.925,.975].
Record the empirical intervals and sampling uncertainty. This is a
conditional finite-direction Gaussian experiment with synthetic
realizations. Catalog-level anisotropic survey covariance and an
isotropically averaged window remain separate.
