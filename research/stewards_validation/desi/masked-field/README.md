# A masked Gaussian-field test of weighted mean subtraction

The 4,476,740 retained DESI development mock1 NGC randoms satisfy 0.8 < z < 2.1 and |Galactic latitude| ≤ 40°. Assign WEIGHT × WEIGHT_FKP to each point's containing Cartesian cell, using a 32³ periodic box of side 9000 Mpc/h centered on the observer. Normalize the 1105 occupied cells' weights to sum to one. The fixed mask is common to all 512 independent Gaussian draws. The adjacent script accepts the original QSO_ffa_NGC_0_clustering.ran.fits path, checks its SHA-256 and emits the result as JSON. The environment used Python 3.12.12, NumPy 2.5.5 and Astropy. Seed 846107 uses NumPy default_rng.

In grid frequency units use P(q)=[1+(|q|/2)²]⁻² with zero DC. FFTs use NumPy's default normalization. The simulation filters real white noise, subtracts the weighted real-space mean, multiplies by the mask and averages squared Fourier amplitudes in shells of width one centered on integer radii. The prediction sums all q directly. For W = FFT(mask), let A = W(k−q), B = W(k)W(−q); the projected variance is Σ P(q)[|A|² − 2 Re(A B*) + |B|²]/32³. Average each variance over shell modes before taking projected/raw ratios. Sampling error uses the paired delta method across independent fields, accounting for covariance between each realization's numerator and denominator.

| Shell | Fourier modes | Exact projected/raw | MC ratio ± one MC SE |
|---|---:|---:|---:|
| 1 | 18 | 0.62633 | 0.61918 ± 0.01896 |
| 2 | 62 | 0.64968 | 0.64681 ± 0.01631 |
| 3 | 98 | 0.77390 | 0.77577 ± 0.01182 |

Dropping the covariance cross term gives 1.33250 on shell 1, reversing the predicted attenuation. This validates the finite-grid global weighted-mean operator for this fixed mask and spectrum. The coarse cell assignment, periodic box, isotropic shell power and artificial field omit first-point line-of-sight multipoles, tracer shot noise, radial selection estimation and the native pypower window. MC errors describe simulation precision only. No survey inference or holdout outcome enters this calculation.

Run `python validate.py /path/to/QSO_ffa_NGC_0_clustering.ran.fits`. The code checks agreement and the omitted-cross-term control against a five-MC-SE numerical tolerance.
