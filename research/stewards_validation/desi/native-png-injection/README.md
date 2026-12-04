# Signed tracer-bias injection through first-point FFT multipoles

We sample a synthetic tracer and its random reference at disjoint positions drawn from the same released mock1 SGC random0 selection, using 0.8 < z < 2.1 and |Galactic latitude| ≤ 40°. A seeded independent four-way random assignment reserves one quarter for the tracer and one for its reference. Both use the released WEIGHT × WEIGHT_FKP. No observed quasars or held-out outcomes enter the estimator.

The real-space tracer is δg = b δm + fNL bφ Φ. We adopt the corrected matter-era convention Φ = 3ℛ/5, bφ = 2 × 1.686 × (b − 1.6), and b = 0.237(1+z)² + 0.771 at z = 1.491. For each periodic Gaussian realization, native CAMB matter power and M = √(Pm/PΦ) set the matter amplitude and the phase-matched potential; δm = M Φ. Finite-box modes from 2π/9000 through 0.024 h/Mpc populate a 96³ grid. Cubic periodic interpolation evaluates the fields at the tracer positions. Weights are multiplied by 1+δg and verified positive. Here bφ is imposed; the exercise does not simulate primordial halo formation. [Tracer response convention](https://arxiv.org/abs/2411.17623)

For each field the native CatalogFFTPower estimator runs five times sequentially at zero, +100, −100 and ±100 with independent potential phases. Box, edges, first-point line of sight, interlacing, TSC and multipoles match the development survey estimator. Every run uses its native α, shot subtraction and normalization. We also express all shot-subtracted powers at the phase-matched zero-case denominator by multiplying by wnorm/wnorm₀. Taking half the signed difference cancels the even (quadratic) response at fixed normalization. All raw powers, denominators and shot-noise levels are retained. Each power is in (Mpc/h)³.

The comparison independently projects the analytic input derivative 2 b bφ Pm/M, restricted to the injected band, through the previously measured full-random SGC-low window. The real-space input is isotropic. It contains no Kaiser velocity field and assumes a single effective redshift; the native first-point estimator still uses the individual sky positions, and the window mixes the input monopole into the output quadrupole. The scalar amplitude uses an equal-weight least-squares projection on the nine measured monopole bins at fixed bias and zero baseline. The quadrupole is an out-of-fit diagnostic. The projection is a development diagnostic, without an observational covariance likelihood. The continuous smooth window approximates the finite periodic lattice; it does not model cubic interpolation, the survey mean constraint, or every noise and normalization effect of the downsampled randoms.

## Reproduction

Use the adjacent [pypower environment](../fit-dev/building.md). From its installed fit-dev directory source `./build-env.sh`, then run `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python /path/to/native-png-injection/recover.py ../pilot/QSO_ffa_SGC_0_clustering.ran.fits`. The driver checks the input digest, applies the released mask and emits [all bandpowers and results](results.json). Errors reported below are Monte Carlo standard errors across eight independent Gaussian phases conditional on the same two random subdivisions.

## Measured response

The 502,988 synthetic objects and 502,717 reference points yielded 40 spectra in 134.5 s. The native odd-amplitude projection recovered **92.85 ± 10.62** for an injected magnitude of 100. Fixing the denominator to the zero case gave **92.59 ± 10.73**. Independent potential phases gave **−21.37 ± 12.25**. Eight fields leave a broad null interval. The one-sided linear projections were **+148.57 ± 16.25** and **−36.61 ± 15.12**. Their asymmetry reveals substantial even power at this amplitude; treating a single signed shift as a linear amplitude estimate fails here.

The table compares the fixed-normalization half-difference against the window prediction for +100. Band errors share fields and are correlated. The monopole decreases across all nine bins. Quadrupole scatter is large relative to the predicted leakage, with several measured means crossing zero.

| k (h/Mpc) | P₀ measured ± SE | P₀ theory | P₂ measured ± SE | P₂ theory |
|---:|---:|---:|---:|---:|
| 0.00316 | 16,260 ± 3,272 | 19,091 | -2,234 ± 5,265 | -1,350 |
| 0.00508 | 13,350 ± 1,674 | 13,616 | -1,728 ± 2,145 | -1,504 |
| 0.00709 | 10,125 ± 789 | 9,916 | 1,810 ± 1,538 | -1,057 |
| 0.00908 | 7,492 ± 409 | 7,574 | 921 ± 1,362 | -748 |
| 0.01106 | 5,803 ± 292 | 6,005 | -259 ± 918 | -576 |
| 0.01305 | 4,744 ± 191 | 4,866 | -168 ± 607 | -472 |
| 0.01505 | 3,875 ± 122 | 4,006 | 32 ± 455 | -403 |
| 0.01704 | 3,195 ± 73 | 3,332 | -260 ± 284 | -349 |
| 0.01903 | 2,659 ± 43 | 2,766 | -299 ± 193 | -295 |

Run `python check_results.py` to independently recover the projections from the 40 stored spectra, normalization factors and template.

[Follow the same fields through radial peculiar-velocity displacements and the native quadrupole estimator.](radial.md)
