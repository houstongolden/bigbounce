# Paired finer-mesh check of the finite-band window

[Protocol](band-mesh-protocol.md) · [Result](band-mesh-result.md) ·
[Raw batches and covariance](band-mesh.json)

![Finite-band responses and paired grid changes at the registered output bin](desi-band-mesh.png)

The same weighted catalogue pairs contribute to both the 96³
and 128³ estimators. Four archived 96³ point-angular expectations
serve as controls for both the coarse response and the paired mesh
change. Disjoint pilot coefficients are fixed before validation.
The finer response is assembled by adding the two corrected
components within each batch, which preserves their covariance.

The covariance axis order is component (coarse, fine minus coarse,
fine), input band, channel, then output bin. It describes
Monte Carlo pair-sampling precision and retains linear dependence
between the three components. It must not be inverted as a survey
covariance.

## Reproduce

Use the environment from [the finite-band archive](../README.md).
From this folder, include the ancestor method folders on
`PYTHONPATH`. The point-control receipts are in the four-radius
folder two levels up. The archived single-direction template is
part of the original [directional-average evidence](../../../../README.md).

```bash
anchor=../../../../spherical-angle-check/angular96.json
"$PYTHON" band_mesh.py "$VERIFIED_MOCK1" "$anchor" "$BOUND_RECEIPTS" ../../../../mesh128.json band-mesh.json
"$PYTHON" verify_band_mesh.py band-mesh.json ../band-profile.json
"$PYTHON" plot_band_mesh.py band-mesh.json desi-band-mesh.png
```

The frozen runner reads the control receipts and original
finite-band result from one directory. In a standalone archive
checkout, set the directory argument to a local fixture containing
the three point control receipts and the finite-band result,
or arrange them by symbolic links. The program binds those
inputs by digest. The input catalogue payload is available
from the original released development data process.
