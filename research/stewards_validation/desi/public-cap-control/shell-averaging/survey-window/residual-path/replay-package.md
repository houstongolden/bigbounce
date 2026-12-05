# Replay a DESI shell diagnostic from local custody inputs

The replay binds one exported native bandpower row, one independent covariance package and four window pairs before fitting. It uses the frozen development acquisition's nine shell edges and cube geometry, checks the ordered multipoles and mode counts, and reconstructs each centered window against its reference operator. Both cuts use the same paired covariance diagnostic.

Supply a manifest with version `desi-shell-replay/v1`, purpose `development` or `custody`, a `bandpowers` reference, a `covariance` reference and `windows` entries named `NGC_low`, `SGC_low`, `NGC_high` and `SGC_high`. Each window entry contains `geometry` and `operator` references. Each reference has a relative `path` confined to the package and a `sha256`. The numerical NPZ operator metadata binds its realization, cap and latitude to the corresponding bandpower row and both catalog digests. The receipt includes the manifest and covariance digests.

For the mock 1 example, stage the files named in [the fixture manifest](mock1-replay-manifest.json) alongside a copy of that manifest. The bandpower row and synthetic covariance are in `desi/manifest-estimator` and its `synthetic-fixture` directory. Use the geometry NPZ files from the parent survey-window directory and the four portable NPZ reference operators in `desi/fit-dev`. Then run:

```sh
python replay_package.py /path/to/package/manifest.json /path/to/package/replayed.json
```

Both cuts reproduced every output field from the direct mock 1 synthetic-covariance fit, including all retained native-coordinate contributions. The test rejected a covariance digest mismatch, a swapped latitude operator, a reference outside the package and a synthetic covariance submitted in custody mode. The development fixture's output SHA-256 was `02f1f2d0e8ee55822208e8a7e5e4f193d27330764a735996f07add56aca0fa48` on the Pro.

Custody mode requires a native covariance package with acquisition lineage. It checks for reused IDs, tracer digests and exact power vectors through the existing covariance loader. Phase independence, the allocation and the operator's authority still require custody evidence. This replay consumes precomputed numerical windows and does not build new windows from raw catalogs. The existing window producer remains tied to the development files. The custody path has yet to be exercised with separately allocated DESI mocks.
