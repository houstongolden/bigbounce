# The tagged DESI quadrupole on two FFT grids

Changing the mesh from 96³ to 128³ moved the signed QSO-first minus LRG-first quadrupole by **+0.004816 percentage points of the fixed 96³ peak** in the prespecified 0.018–0.020 h/Mpc bin. The standard error was **0.003590 percentage points**, and the approximate 95% Monte Carlo interval was **[-0.002288, +0.011920] percentage points**. The interval does not lie completely inside the prespecified ±0.01 percentage-point tolerance.

The 96³ and 128³ order contrasts were -0.010811% and -0.005995% of the same peak. The two runs used the same 128 weighted draws from 129,007 same-angle, different-radius pairs in the southern low-latitude region of the released DESI LRG–QSO development mock 1. Box geometry, Fourier shells, TSC, interlacing, compensation and the first-point line of sight were fixed. The mode counts and centroids matched in every shell. Reversing tracer order preserved the catalog-pair monopoles within 5.55e-16 in raw estimator units.

The [plot](desi-mesh-resolution.png) shows all nine bins. The shaded highest bin is the prespecified comparison. Individual error bars describe Monte Carlo sampling of fixed catalogue pairs, with a paired interval for the change. The result covers these two grids and one development-mock selection. Held-out matched-mock covariance and significance in survey data remain unresolved.

## Reproduce

Use the catalogue manifests, pinned Python environment and setup from the [original mesh experiment](README.md#replay). The fixed 96³ normalization is bound by SHA-256. Each Pro CPU execution used one MPI rank and one numerical thread. The shared-function release replay produced the same JSON bytes as the initial execution. The result SHA-256 is `c7c955bd9007aef54d665043443ad4538d7d8ecf10e8d433e0e778a334068198`.

```sh
python compare_resolution.py "$CATALOG" \
  "$DESI_SOURCE/cross-tracer-intake/mock1-lrg-official.json" \
  "$DESI_SOURCE/cross-tracer-intake/lrg-qso-native-results.json" \
  sgc-confirmation.json mesh-resolution.json
python plot_mesh_resolution.py mesh-resolution.json desi-mesh-resolution.png
```

[Registered procedure](mesh-resolution-protocol.md) · [Machine-readable result](mesh-resolution.json) · [Independent methods reviews](mesh-resolution-review.md) · [CatalogFFTPower estimator documentation](https://pypower.readthedocs.io/en/latest/api/api.html#pypower.fft_power.CatalogFFTPower)
