# Exact spatial-pair estimates for the DESI angular response

[Registered-bin result and independent repeat](result.md) ·
[Registered pair protocol](protocol.md) ·
[Nine-bin result](profile-result.md) ·
[Nine-bin protocol](profile-protocol.md)

![Both independently sampled quadrupole intervals are below zero at the registered bin](desi-direct-pair.png)

For the nine-bin run, the two quadrupole series use the same set of
catalogue pairs. The raw receipt retains the common batch estimates
and the covariance in channel-major order. The figure displays the
direct spherical-kernel estimate and its difference from the order-17
control on the same output grid.

![Direct and order-17 response curves, with residuals](desi-exact-angular-profile.png)

## Reproduce

Use the [parent exhibit's environment and pinned inputs](../README.md)
with the earlier [spherical-angle receipt](../spherical-angle-check/angular96.json).
Use a one-rank MPI process and one BLAS thread, retaining the output
paths and source digests from the reviewed archive.

```bash
stewards_desi="$STEWARDS_CHECKOUT/research/stewards_validation/desi"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONPATH=".:../spherical-angle-check:..:$ESTIMATOR_EXHIBIT:$BIGBOUNCE_CHECKOUT/research/desi_tagged_mesh_20261205/precision:$BIGBOUNCE_CHECKOUT/research/desi_tagged_lattice_20261205:$stewards_desi/cross-tracer-intake:$stewards_desi/fit-dev"
anchor=../spherical-angle-check/angular96.json
"$PYTHON" direct_pairs.py "$VERIFIED_MOCK1" "$anchor" "$NEW_REGISTERED_OUTPUT"
"$PYTHON" profile.py "$VERIFIED_MOCK1" "$anchor" "$NEW_PROFILE_OUTPUT"
```

The independent one-bin repeat used the same code and a different seed.
To replay it, launch Python with the installed paths above, set
`direct_pairs.SEED = 20261205675`, then call
`direct_pairs.main(catalogue, anchor, output)` with `Path` arguments.
The scripts refuse to overwrite an existing result.

[Four input radii](radial/README.md) extend the exact spatial-pair
calculation across wavelengths and quantify the changes in sign.
