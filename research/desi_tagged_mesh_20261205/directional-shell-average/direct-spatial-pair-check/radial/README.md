# Four-radius DESI response on the development mask

[Protocol](radial-protocol.md) · [Result](radial-result.md) · [Raw batches and covariance](radial-profile.json)

![Ordered DESI quadrupoles for four input radii and nine output bins](desi-radial-profile.png)

This experiment extends the [single-radius direct spatial-pair
check](../README.md) using the same released DESI mock-1 mask and
four point input wavenumbers. The fixed reference peaks are shared
across all radii. The pair catalogue is sampled once per batch
and reused across radii, channels and output bins.

## Reproduce

Use the Python environment and pinned data from
[the one-radius archive](../README.md). Run from this directory and
add the parent directory to its `PYTHONPATH` so `direct_pairs.py`
is importable. Point `anchor` at
`../../spherical-angle-check/angular96.json`. Preserve fresh output
paths for each command.

```bash
anchor=../../spherical-angle-check/angular96.json
for index in 0 1 3; do
  "$PYTHON" radial_baseline.py "$VERIFIED_MOCK1" "$anchor" "$index" "radial-reference-$index.json"
done
"$PYTHON" radial_profile.py "$VERIFIED_MOCK1" "$anchor" . radial-profile.json
"$PYTHON" verify_radial.py radial-profile.json ../exact-angular-profile.json
"$PYTHON" plot_radial.py radial-profile.json desi-radial-profile.png
```

The covariance is of the Monte Carlo mean over pair draws. It has
108 rows and columns in input-radius, channel, then output-bin
order. Its rank is at most 31. It cannot be used as an invertible
survey or likelihood covariance. Every reported interval conditions
on this one released mask, one mesh, and one fixed estimator.

[Finite input bands](band-window/README.md) extend the point-radius
result to the full finite monopole-input grid on this mask.
