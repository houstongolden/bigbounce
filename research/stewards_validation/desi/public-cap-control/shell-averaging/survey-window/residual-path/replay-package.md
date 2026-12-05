# Replay a DESI shell diagnostic from local custody inputs

The replay binds one exported native bandpower row, one independent covariance package and four window pairs before fitting. It uses the frozen development acquisition's nine shell edges and cube geometry, checks the ordered multipoles and mode counts, and reconstructs each centered window against its reference operator. Both cuts use the same paired covariance diagnostic.

Supply a manifest with version `desi-shell-replay/v1`, purpose `development` or `custody`, a `bandpowers` reference, a `covariance` reference and `windows` entries named `NGC_low`, `SGC_low`, `NGC_high` and `SGC_high`. Each window entry contains `geometry` and `operator` references. Each reference has a relative `path` confined to the package and a `sha256`. The numerical NPZ operator metadata binds its realization, cap and latitude to the corresponding bandpower row and both catalog digests. The receipt includes the manifest and covariance digests.

For the mock 1 example, stage the files named in [the fixture manifest](mock1-replay-manifest.json) alongside a copy of that manifest. The bandpower row and synthetic covariance are in `desi/manifest-estimator` and its `synthetic-fixture` directory. Use the geometry NPZ files from the parent survey-window directory and the four portable NPZ reference operators in `desi/fit-dev`. Then run:

```sh
python replay_package.py /path/to/package/manifest.json /path/to/package/replayed.json
```

Both cuts reproduced every output field from the direct mock 1 synthetic-covariance fit, including all retained native-coordinate contributions. The test rejected a covariance digest mismatch, a swapped latitude operator, a reference outside the package and a synthetic covariance submitted in custody mode. The development fixture's output SHA-256 was `02f1f2d0e8ee55822208e8a7e5e4f193d27330764a735996f07add56aca0fa48` on the Pro.

Custody mode requires a native covariance package with acquisition lineage. It checks for reused IDs, tracer digests and exact power vectors through the existing covariance loader. Phase independence, the allocation and the operator's authority still require custody evidence. The custody path has yet to be exercised with separately allocated DESI mocks.

## Build the package from raw catalogs

Use a checksum-pinned covariance-free catalog manifest with the same acquisition used by the native estimator. The builder computes the bandpowers and matched windows from the same selected rows. It checks all four input hashes before reduction and checks their file identities again before publishing the manifest. The destination must be a new directory. If an interrupted run leaves files behind, use a fresh directory. The manifest is the final output.

```sh
python build_replay_package.py catalog-manifest.json catalog-root covariance.json new-package --purpose development
python replay_package.py new-package/manifest.json replayed.json
```

The Pro verified this path with four synthetic FITS inputs generated with PCG64 seed 492510, 4,000 tracers and 24,000 randoms per cap. Galactic longitude was uniform within 40 degrees of 75 and 255 degrees, and signed latitudes were uniform from 12 to 72 degrees north or south respectively. Redshift, weight and FKP weight were uniform on 0.85–2.05, 0.65–1.35 and 0.88–1.0. The builder's 72 bandpowers matched the native exporter byte for byte. Its random fixture failed the existing bounded fit, with no completed replay output. A separate power vector injected through the fitted shell operators at biases equal to the model fiducial and fNL values −6 and +9 recovered the contrast +15 in both cuts to within 10⁻⁶. The public mock 1 raw-catalog comparison remains pending transfer.
