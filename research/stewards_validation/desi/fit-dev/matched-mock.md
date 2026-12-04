# How much does the latitude window change a DESI mock fit?

Using a whole-cap window on each half of a single quasar mock reversed the sign of the fitted high-minus-low contrast. With nine Fourier bins and latitude-specific windows it was +10.28. With whole-cap windows it was −12.18. Omitting the first bin moved those two diagnostics to +54.70 and +108.13. These values come from one already-open public development realization and a deliberately simple least-squares objective. They have no calibrated significance. They do not update the previously inspected observed-data contrast.

![Noiseless template recovery and one measured development mock under two window choices](matched-mock.png)

### What was measured

All four mock-1 catalog files were checked against their recorded release hashes. We built six pypower matrices directly from their FKP-weighted objects and randoms: low, high and the complete parent cap for both NGC and SGC. The full matrices include cross-footprint pairs by construction. The full-cap counts and total weights equal the sums of the halves. Every matrix has 3,219 input coefficients and 18 output bandpowers. A random input spectrum produced identical output in the portable NumPy and native pypower matrix operations. Each kernel initially uses random index 0, a 96³ mesh, first-point line of sight with first-order wide-angle resummation and the documented finite transform bandwidth. [Kernel hashes](windows-mock1-portable.json) · [Development sample](https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/mocks/EZmock/dark/v1/mock1/)

We fitted the measured quadrupole and monopole in both caps simultaneously for each latitude half, sharing b and local fNL across its two caps. Catalogue redshifts span 0.8 < z < 2.1. Theory uses total linear matter power evaluated directly with CAMB at z_eff=1.491, fixed merger parameter p=1.6 and the Kaiser growth rate f=(fσ₈)/σ₈. All bandpowers in the same power units have equal weight. Three optimizer starts were cross-checked by profiling the exact quartic loss in bias, including stationary roots and bounds at each trial fNL. A unit-spaced fNL grid over [−1000,1000] identified candidate minima for continuous refinement. The scalar profile and joint optimizer agreed on minimum loss and fNL for all eight measured-data fits. [Measured input](fft-full.json) · [Fit table and profiles](mock1-development-fit.json)

| Development mock | Matched low | Matched high | Whole-cap low | Whole-cap high |
|---|---:|---:|---:|---:|
| All nine bins | −50.86 | −40.57 | −33.59 | −45.77 |
| First bin removed | −82.50 | −27.80 | −138.18 | −30.04 |

The equal weights, common growth and simplified nuisance model are development choices. Residual white noise is fixed to zero; survey global, radial and angular integral constraints are not calibrated; covariance between bins, caps and latitudes is unavailable here. A large point estimate on one mock conveys neither a false-positive probability nor an observational limit. The window-dependence shown here is specific to this statistic. The whole-cap tests are computed on each mock cap and do not reconstruct the archived official combined window. [DESI analysis and treatment of survey effects](https://arxiv.org/html/2411.17623v2)

### Primordial-potential normalization

The fitted PNG coefficient uses Δb=2δ_c(b−p)fNL/M(k,z), with δ_c=1.686 and positive M=√(P_m/P_Φ). For Φ=(3/5)ℛ the dimensional primordial potential spectrum is P_Φ=(9/25)(2π²/k³)A_s(hk/k_pivot)^(n_s−1). Here k is the numerical wavenumber in h/Mpc, k_pivot=0.05 Mpc⁻¹, and both P_m and P_Φ are in (Mpc/h)³. The factor h enters the tilt ratio once. CAMB supplies P_m at each redshift directly; the present-day sigma8-normalized growth factor is retained only as a diagnostic of the previous approximation. [DESI equations 2, 3 and 7](https://arxiv.org/html/2411.17623v2#S2.E3) · [CAMB transfer conventions](https://camb.readthedocs.io/en/latest/transfer_variables.html)

At 157 native CAMB wavenumbers, M agreed with the signed density-to-curvature output multiplied by (5/3)k_phys² to relative errors below 8.1×10⁻⁸ at z=1.491 and 7.0×10⁻⁸ at z=0. Both were positive everywhere tested. On the theory grid the new/previous transfer ratio spans 0.78621–0.78828 at z=1.491 (0.78689 near k=0.003 h/Mpc). All spectra and fits were recomputed. The angular-projection check independently evaluates P_m in Mpc³ and the CAMB primordial spectrum at physical k before applying the h³ output conversion. [Normalization checks and recovery table](matched-response.json)

### Two independent numerical checks

1. **Known cosmological template.** We projected noiseless Kaiser spectra with local scale-dependent bias (fNL = −10, 0, +10) through each true mock latitude window, then fitted matched and deliberately mismatched windows. Direct Gauss–Legendre projection of the angular spectrum agreed with the analytic polynomial model to 1.9×10⁻¹⁰ in power units over ten windows. All matched fits recovered fNL to 3.4×10⁻¹⁴. For input zero, substituting the full-cap window returned +2.48 and +0.68 in the northern low/high halves, and +6.69 and −0.22 in the southern halves. These are properties of the finite model and loss. They do not measure coverage or identify the cause of the observed latitude difference. [All 96 cases](matched-response.json)
2. **Actual object-weight injection.** Keeping the randoms fixed, we multiplied each development object's weight by 1+a[cos(0.002x)−its weighted footprint mean], with amplitudes 0, ±0.03 and ±0.06; x is in Mpc/h. Total object weight and Fourier mode support stayed fixed. We recomputed native FFT multipoles, shot noise and FKP normalization for each amplitude. At fixed power denominator, the ±0.03 responses predicted the ±0.06 spectra to within 1.18×10⁻⁶ (Mpc/h)³ in absolute power across all four masks. Using the recomputed native denominator changed the odd response vector by 0.011%–1.863% in Euclidean norm relative to its fixed-denominator counterpart. A deterministic selection wave is different from primordial non-Gaussianity. Quadratic closure alone cannot establish that a shot-noise formula or projection is correct: an incorrect quadratic term would close as well. [NGC low](injection-NGC-low.json) · [NGC high](injection-NGC-high.json) · [SGC low](injection-SGC-low.json) · [SGC high](injection-SGC-high.json)

### Reproduce

Use the pinned estimator environment in building.md, plus CAMB 2.0.5 for the two modeling scripts. Include the original research/desi_png_reproduction/camb_transfer.py from the same tree. Portable NPZs here permit re-running both model fits without fetching the catalogues. The figure uses Matplotlib.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python matched_response.py
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python development_fit.py
python plot_matched_mock.py
```

For fresh object-level measurements, set up the pilot catalogs, run `fft-full.py mock1` and load the single-rank build environment. For each cap run `fft-full.py mock1 CAP SIDE window` for low, high and full, then `export_windows.py --sample mock1`. Run `fft-full.py mock1 CAP SIDE injection` for low and high only. Run each memory-intensive subprocess sequentially. The two data halves are correlated through cosmological structure. A paired covariance needs separately allocated realizations, pipeline-matched selection and the appropriate integral constraints. Development templates generated with the same operator cannot independently validate the operator's physical normalization or anisotropic response.
