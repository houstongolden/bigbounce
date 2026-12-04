# How much does the latitude window change a DESI mock fit?

Using a whole-cap window on each half of a single quasar mock reversed the sign of the fitted high-minus-low contrast. With nine Fourier bins and latitude-specific windows it was +13.18. With whole-cap windows it was −15.39. Omitting the first bin moved those two diagnostics to +69.60 and +137.55. These values come from one already-open public development realization and a deliberately simple least-squares objective. They have no calibrated significance. They do not update the previously inspected observed-data contrast.

![Noiseless template recovery and one measured development mock under two window choices](matched-mock.png)

### What was measured

All four mock-1 catalog files were checked against their recorded release hashes. We built six pypower matrices directly from their FKP-weighted objects and randoms: low, high and the complete parent cap for both NGC and SGC. The full matrices include cross-footprint pairs by construction. The full-cap counts and total weights equal the sums of the halves. Every matrix has 3,219 input coefficients and 18 output bandpowers. A random input spectrum produced identical output in the portable NumPy and native pypower matrix operations. Each kernel initially uses random index 0, a 96³ mesh, first-point line of sight with first-order wide-angle resummation and the documented finite transform bandwidth. [Kernel hashes](windows-mock1-portable.json) · [Development sample](https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/mocks/EZmock/dark/v1/mock1/)

We fitted the measured quadrupole and monopole in both caps simultaneously for each latitude half, sharing b and local fNL across its two caps. Catalogue redshifts span 0.8 < z < 2.1. Theory uses the repository's CAMB linear power and transfer shape, a common z_eff=1.491, fixed merger parameter p=1.6 and fixed growth derived from the ratio of CAMB sigma8 and f-sigma8. All bandpowers in the same power units have equal weight. Three optimizer starts were cross-checked by profiling the exact quartic loss in bias, including stationary roots and bounds at each trial fNL. A unit-spaced fNL grid over [−1000,1000] identified candidate minima for continuous refinement. The scalar profile and joint optimizer agreed on minimum loss and fNL for all eight measured-data fits. [Measured input](fft-full.json) · [Fit table and profiles](mock1-development-fit.json)

| Development mock | Matched low | Matched high | Whole-cap low | Whole-cap high |
|---|---:|---:|---:|---:|
| All nine bins | −64.87 | −51.68 | −42.91 | −58.29 |
| First bin removed | −105.15 | −35.55 | −175.98 | −38.43 |

The equal weights, common growth and simplified nuisance model are development choices. Residual white noise is fixed to zero; survey global, radial and angular integral constraints are not calibrated; covariance between bins, caps and latitudes is unavailable here. A large point estimate on one mock conveys neither a false-positive probability nor an observational limit. The window-dependence shown here is specific to this statistic. The whole-cap tests are computed on each mock cap and do not reconstruct the archived official combined window. [DESI analysis and treatment of survey effects](https://arxiv.org/html/2411.17623v2)

### Two independent numerical checks

1. **Known cosmological template.** We projected noiseless Kaiser spectra with local scale-dependent bias (fNL = −10, 0, +10) through each true mock latitude window, then fitted matched and deliberately mismatched windows. Direct Gauss–Legendre projection of the angular spectrum agreed with the analytic polynomial model to 2.0×10⁻¹⁰ in power units over ten windows. All matched fits recovered fNL to 1.2×10⁻¹³. For input zero, substituting the full-cap window returned +3.14 and +0.86 in the northern low/high halves, and +8.49 and −0.28 in the southern halves. These are properties of the finite model and loss. They do not measure coverage or identify the cause of the observed latitude difference. [All 96 cases](matched-response.json)
2. **Actual object-weight injection.** Keeping the randoms fixed, we multiplied each development object's weight by 1+a[cos(0.002x)−its weighted footprint mean], with amplitudes 0, ±0.03 and ±0.06; x is in Mpc/h. Total object weight and Fourier mode support stayed fixed. We recomputed native FFT multipoles, shot noise and FKP normalization for each amplitude. At fixed power denominator, the ±0.03 responses predicted the ±0.06 spectra to within 1.18×10⁻⁶ (Mpc/h)³ in absolute power across all four masks. Using the recomputed native denominator changed the odd response vector by 0.011%–1.863% in Euclidean norm relative to its fixed-denominator counterpart. A deterministic selection wave is different from primordial non-Gaussianity. Quadratic closure alone cannot establish that a shot-noise formula or projection is correct: an incorrect quadratic term would close as well. [NGC low](injection-NGC-low.json) · [NGC high](injection-NGC-high.json) · [SGC low](injection-SGC-low.json) · [SGC high](injection-SGC-high.json)

### Reproduce

Use the pinned estimator environment in building.md, plus CAMB 2.0.5 for the two modeling scripts. Include the original research/desi_png_reproduction/camb_transfer.py from the same tree. Portable NPZs here permit re-running both model fits without fetching the catalogues. The figure uses Matplotlib.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python matched_response.py
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python development_fit.py
python plot_matched_mock.py
```

For fresh object-level measurements, set up the pilot catalogs, run `fft-full.py mock1` and load the single-rank build environment. For each cap run `fft-full.py mock1 CAP SIDE window` for low, high and full, then `export_windows.py --sample mock1`. Run `fft-full.py mock1 CAP SIDE injection` for low and high only. Run each memory-intensive subprocess sequentially. The two data halves are correlated through cosmological structure. A paired covariance needs separately allocated realizations, pipeline-matched selection and the appropriate integral constraints. Development templates generated with the same operator cannot independently validate the operator's physical normalization or anisotropic response.
