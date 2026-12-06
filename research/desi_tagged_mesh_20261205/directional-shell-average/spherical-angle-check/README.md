# A fixed-wavelength spherical average of the DESI mask response

[Read the result](result.md) for the registered-bin values and the
different level of agreement across the full range of output bins.

![Three angular estimates and the single direction on the southern QSO–LRG mask](desi-angular-continuum.png)

[Protocol](protocol.md) · [Numerical receipt](angular96.json) ·
[Pair controls](pair-oracle.json) · [Independent methods checks](reviewer-receipt.md)

## Reproduce

Use the exact environment and eight development mock-1 FITS files from
the [parent exhibit](../README.md). Mount the pinned estimator release,
the BigBounce precision and lattice helpers, the stewards intake
checkout, and the verified catalogue read-only. Use the parent
`dependencies.json` to check the Python helpers and intake sidecars.

```bash
stewards_desi="$STEWARDS_CHECKOUT/research/stewards_validation/desi"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONPATH="..:$ESTIMATOR_EXHIBIT:$BIGBOUNCE_CHECKOUT/research/desi_tagged_mesh_20261205/precision:$BIGBOUNCE_CHECKOUT/research/desi_tagged_lattice_20261205:$stewards_desi/cross-tracer-intake:$stewards_desi/fit-dev"
"$PYTHON" angular_average.py "$VERIFIED_MOCK1" ../mesh96.json "$NEW_ANGULAR_OUTPUT"
"$PYTHON" pair_oracle.py > "$NEW_PAIR_OUTPUT"
"$PYTHON" check_result.py
```

`angular_average.py` verifies the exact parent lattice record and the
native spectrum receipt. The mode number, observer, cap, catalogue
weights, Fourier bins, and grid are frozen. `check_result.py` reads
the archived output and recomputes the tabulated comparisons. See the
[execution receipt](execution-receipt.json) for the observed CPU timing.
