# Count sampling degrades recovery of an injected +100 latitude contrast

With independent Poisson halves, bandpowers are unbiased conditional on each continuous field and fixed mask. The nonlinear, bounded fit need not inherit this property. Both summaries failed the [preregistered robustness gate](protocol.md) at both synthetic densities over 32 paired phases.

| Summary | Mean objects per site | Mean fitted contrast | RMSE around +100 | Paired shift from continuous (95% MC interval) | Regional bound hits / 64 |
|---|---:|---:|---:|---:|---:|
| Mean-removed field | continuous | 94.68 | 19.80 | reference | 0 |
| Mean-removed field | 1 | 87.77 | 45.90 | −6.91 [−21.02, 7.19] | 0 |
| Mean-removed field | 0.1 | 56.87 | 180.56 | −37.81 [−102.91, 27.28] | 11 |
| Raw-minus-mean power | continuous | 94.92 | 20.56 | reference | 0 |
| Raw-minus-mean power | 1 | 88.60 | 46.46 | −6.33 [−20.45, 7.80] | 0 |
| Raw-minus-mean power | 0.1 | 35.96 | 190.12 | −58.96 [−125.69, 7.76] | 12 |

Every shift interval includes zero. Precision loss alone exceeds the 1.5× RMSE threshold in all four cases. Ignoring shot noise in the half-sample autos caused 58–64 of 64 regional fits to reach bounds. The fitted difference can then look small even when the injection is +100.

Each site's two count draws have the same nonnegative intensity. Subtracting the regional mean is linear, so the independent half-field cross has the continuous-control expectation even after this operation. The first-point quadrupole uses both orderings. The masks and phases are shared across latitude and methods. Neither region required any intensity clipping. Sampling uses independent counts conditional on a shared smooth field, one galaxy-response prescription and an arbitrary density per discrete support point. The interval measures finite-phase Monte Carlo error conditional on the frozen training set. This experiment does not determine DESI tracer density, the true response bias, or sky constraints.

Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python sample.py` with NumPy, SciPy, the parent recovery inputs and verified selected geometry files from the angular and paired-latitude studies. [Full numerical receipt](results.json) and [raw per-phase spectra, fitted amplitudes and counts](draws.npz) include both density controls. Observations have axes case, phase, region, estimator, pole and bin. Estimates have axes case, phase, region and estimator. Recovered linear spectra agree with the archived polynomial at relative maximum 1.46e−14. The independent polarization identity agreed within 2.39e−14. Wall time was 32.7 seconds and peak resident memory was 712 MiB on the Pro.
