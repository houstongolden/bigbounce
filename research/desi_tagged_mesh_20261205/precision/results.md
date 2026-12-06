# Fixed follow-up for the DESI development grid comparison

Changing the numerical FFT mesh from 96³ to 128³ shifted the QSO-first minus LRG-first quadrupole by **+0.005899 percentage points** of the fixed native 96³ peak. The paired Monte Carlo standard error was **0.001542 points**. The approximate 95% interval was **[+0.002871, +0.008927]**. The full interval lies inside the prespecified ±0.01-point tolerance.

![Pilot and follow-up intervals against the numerical tolerance](desi-fixed-grid-precision.png)

The follow-up used 647 draws with replacement from 129,007 eligible matched pairs. It contained 642 distinct pairs. The pilot informed the design. The estimator uses only the fresh draws, which can independently select a pair also drawn in the pilot. The same weighted draw was evaluated in both tracer orders on both meshes, with unchanged mode counts and centroids. The maximum monopole order error was 4.44e-16 in unit-pair estimator units. The follow-up interval was 42.6% as wide as the pilot interval. The run took 26.3 minutes on one CPU rank on a MacBook Pro.

This measures Monte Carlo precision for the Southern Galactic Cap low-latitude selection of one released mock, in the prespecified 0.018–0.020 h/Mpc bin. The other bins are diagnostics. The held-out ensemble remained sealed. Testing these two grids and one cell does not establish survey covariance or convergence at finer meshes.

## Reproduce

Start from the [pilot replay instructions](../mesh-resolution.md#reproduce) and the same manifest-pinned catalogue, source normalization receipt, confirmation JSON and software. Preserve the pilot result as a separate input. The follow-up's inputs and fixed decision rule are in [the protocol](protocol.md). From this directory run the comparison once with the released, checksum-verified inputs.

```sh
shasum -a 256 -c frozen.sha256
python compare_resolution.py "$CATALOG" \
  "$LRG_MANIFEST" "$NATIVE_RECEIPT" "$CONFIRMATION" precision-replay.json
python plot_precision.py ../mesh-resolution.json precision-replay.json replay.png
```

[Download all nine bins](results.json). Result SHA-256 `f613536e2b168b04f790f7fe886f40a735d8b3b0fe234822d3f5661964f17116`.
