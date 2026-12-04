# Single-sided recovery of an injected latitude contrast

A survey provides one spectrum per region. Subtracting positive and negative injections with the same phases can measure a derivative exceptionally well, yet that diagnostic never has to infer the amplitude from an unknown realization. Here each fit receives a single spectrum with an unknown Gaussian matter realization. Training and evaluation fields use disjoint seeds. High and low share phases within each realization, as do the scenarios used to measure transfer.

We generate a linear real-space tracer field bδₘ + fNL bφΦ. Its matter power and phase-matched potential use the existing CAMB convention Φ=3ℛ/5. The toy model represents scale-dependent tracer bias with known b and bφ. The parameters are in fNL units under that assumption. This procedure does not evolve a primordial non-Gaussian density field, sample galaxies with Poisson noise, or fit measured tracer data.

Each latitude uses a deterministic one-in-16 subset of its checksum-verified mock1 NGC random geometry. At every selected position we interpolate the incident fields cubically and apply its catalog weight. A 96³ NGP output mesh measures all archived first-point monopole and quadrupole bins, with common sum-weight normalization and inclusive self terms. The field estimator removes the fitted weighted mean before squaring. The comparator subtracts the power of the fitted mean from raw power. The mask is applied to the injected field at its measured positions, independently of the ensemble mean polynomial used to invert bandpowers. This gridded geometry experiment does not substitute for the native interlaced TSC survey pipeline.

The training ensemble supplies the mean quadratic power model and fixed inverse marginal-variance weights per bin. The polynomial coefficients derive from the Fourier transforms of the two input components; direct deposition of the combined tracer at +37 independently tests them. The estimator searches every real stationary point of the quartic residual loss and its endpoints. Same-estimator calibration tests recovery under each measurement convention. Applying field calibration to comparator data tests convention mismatch. Equal or unequal responses alone cannot establish coverage.

## Reproduction

Reuse the existing CAMB and SciPy fit-dev environment. From the fit-dev installation directory, source `build-env.sh` and run `inject.py`, `fit.py`, then `check.py` with its Python interpreter, setting `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1`. The first command uses only the two local cached selections from adjacent angular-response and radial-latitude studies. The remaining commands work directly from `powers.npz`, which retains every field's powers as polynomial coefficients. Array axes and units are documented in `input.json`. The held-aside synthetic evaluation seeds are development simulations, independent of the training seeds. No survey holdout was accessed.

[Frozen protocol](protocol.md) · [Input identity and injection checks](input.json) · [Recovery statistics](recovery.json) · [Raw power coefficients](powers.npz) · [Per-field fits and bootstrap samples](fits.npz)

## Recovery in fNL units

The common input was +20. Each fit saw only one injected spectrum per footprint, without access to its seed’s unperturbed spectrum or to an opposite-sign companion. Across 96 fresh fields, the mean recovered high-minus-low contrasts were:

| Joint monopole and quadrupole fit | Input 0 | Input +100 | Input −100 | Paired transfer, target 100 | 95% interval including training resampling |
|---|---:|---:|---:|---:|---:|
| Field-level mean removal | −5.22 | +96.08 | −107.14 | 101.61 | 97.82 to 105.30 |
| Comparator, own calibration | −5.33 | +95.91 | −107.52 | 101.72 | 98.21 to 105.45 |
| Comparator, field-level calibration | −5.31 | +96.49 | −108.23 | 102.36 | 98.81 to 106.31 |

The transfer is half the difference between the means in the +100 and −100 scenarios. A constant offset cancels in this statistic. The nonzero null and the individual signed means are therefore necessary to interpret it. For the field-level fit the across-field contrast standard deviations were 18.50, 22.21 and 22.57 in the zero, positive and negative cases. These are single-realization dispersions. The bootstrap intervals in the table quantify uncertainty in the recovered ensemble transfer and do not provide confidence intervals on a single sky realization.

Both matched joint fits passed every preregistered criterion, including no boundary solutions and common-amplitude biases under 1.51 units. The mismatched calibration also passed this test; the measured difference between the two mean-removal prescriptions does not by itself establish a large fNL bias here. Monopole-only fits recovered transfers of 101.68 and 101.76. **Quadrupole-only recovery failed for both prescriptions:** field-level transfer was −7.32 (conditional 95% interval −31.41 to +16.77), and comparator transfer was −22.00 (−40.91 to −3.08). Across scenarios, 14.1–34.4% of quadrupole-only regional fits hit ±200. The real-space input is isotropic, so the quadrupole here measures mask leakage and realization fluctuations. It cannot carry this amplitude fit alone under the tested model and weighting.

The raw receipt contains both poles in all nine shells for 279,796 low-latitude and 445,981 high-latitude weighted positions. Coefficient closure agreed with direct +37 field deposition to 6.92 × 10⁻¹⁵ relative to peak power. An independent 0.1-unit global grid search checked 72 fits, with a maximum 0.050-unit discrepancy. Generating all 160 fields took 109 s with 0.94 GB peak resident memory.

Deployment to a survey analysis would require native catalog-estimator transfer under redshift-space distortions, tracer-bias nuisance calibration, shot-noise and selection modeling, and covariance from independent matched realizations. The reported intervals cover Monte Carlo uncertainty in this specified injection.
