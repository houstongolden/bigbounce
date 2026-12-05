# Fitting noisy fields on native and selection-support positions

For an injected high-minus-low contrast of +100, the joint field-level fit recovered a mean of **102.73** on native mock1 tracer positions and **101.51** on selection support. At zero injected contrast the means were −0.09 and −0.43. Both geometries passed the preregistered field-level mean-recovery criterion. Object noise increased the +100 field-level RMSE from 23.69 without noise to 67.28 and 64.84. The 64 phases do not establish equivalence between the geometries.

| Injection | Mean-removal summary | Mean fitted contrast, native / support | RMSE, native / support | Paired difference in mean, 95% interval | Native/support RMSE ratio, 95% interval |
|---|---|---:|---:|---:|---:|
| 0 | Field-level | −0.09 / −0.43 | 69.96 / 73.64 | +0.35 [−26.66, 29.52] | 0.950 [0.776, 1.162] |
| 0 | Raw-minus-template power | −1.10 / +1.22 | 70.58 / 75.88 | −2.32 [−30.69, 28.09] | 0.930 [0.765, 1.134] |
| +100 | Field-level | 102.73 / 101.51 | 67.28 / 64.84 | +1.22 [−22.95, 24.55] | 1.038 [0.800, 1.349] |
| +100 | Raw-minus-template power | 105.29 / 103.24 | 67.96 / 67.46 | +2.04 [−23.44, 26.18] | 1.007 [0.782, 1.294] |

None of the four comparisons passed the ±20 mean-difference and 0.8–1.25 RMSE-ratio interval gates. Every mean-difference interval includes zero and every ratio interval includes one. Seven of eight noisy fits passed the separate mean-recovery check: the native +100 raw-minus-template mean-error interval extended to +21.64 [lower endpoint −11.75]. No fit hit a regional bound. The intervals resample 64 independent phases, keeping both regions, count geometries, injections and summary prescriptions paired. Each geometry has independent counts conditional on its smooth field. The fixed 64-field calibration is outside this resampling.

The +100 input is (−30,+70) by latitude. Null injection sets both amplitudes to zero while retaining the fluctuating matter field. Both geometries use exactly the same smooth signal deposited on the support. Count residuals live on true mock1 tracer positions or on the support positions at the scalar-matched rate. In both cases the realized mean is removed through the original support template. Each cross-spectrum averages the two first-point endpoint orderings. This controlled heteroscedastic count experiment uses one development geometry, fixed bias and continuous-response training. It does not generate a survey catalogue, calibrate inference on independent mocks, or measure a sky contrast.

**Checks.** The minimum rate multiplier (1+δ) was 0.52045. The matched zero-noise spectra agreed with archived polynomials to 1.46×10⁻¹⁴ relative error. Enumerating two independent Poisson halves on a deterministic active site reproduced the continuous cross mean within 2.13×10⁻¹⁶. A second quartic implementation replayed all 1,536 regional fits to 2.56×10⁻¹³ in fNL units. The main fit ran in 138 seconds, using 884 MiB peak resident memory.

**Reproduce.** Use the selected support assets and frozen parent training inputs. Set OPENBLAS_NUM_THREADS and VECLIB_MAXIMUM_THREADS to 1. Run `python native.py /path/to/cache.npz /path/to/mock1/QSO_ffa_NGC_clustering.dat.fits` to extract a disposable native cache from the released, hash-verified FITS (omit the second argument to stream the official source). Run `python recovery.py /path/to/cache.npz` and `python replay.py`. The cache uses released WEIGHT × WEIGHT_FKP and the same 0.8 < z < 2.1 northern cap latitude split as the parent run. No extra FITS download was needed for the completed benchmark.

[Frozen protocol](protocol.md) · [Full results and gates](results.json) · [Per-phase spectra and fits](fits.npz)
