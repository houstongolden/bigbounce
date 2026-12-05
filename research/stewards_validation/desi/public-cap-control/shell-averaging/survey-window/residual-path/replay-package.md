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

The Pro verified this path with four synthetic FITS inputs generated with PCG64 seed 492510, 4,000 tracers and 24,000 randoms per cap. Galactic longitude was uniform within 40 degrees of 75 and 255 degrees, and signed latitudes were uniform from 12 to 72 degrees north or south respectively. Redshift, weight and FKP weight were uniform on 0.85–2.05, 0.65–1.35 and 0.88–1.0. The builder's 72 bandpowers matched the native exporter byte for byte. Its random fixture failed the existing bounded fit, with no completed replay output. A separate power vector injected through the fitted shell operators at biases equal to the model fiducial and fNL values −6 and +9 recovered the contrast +15 in both cuts to within 10⁻⁶.

## Public mock 1 raw comparison

All four public mock 1 FITS inputs were verified against their known SHA-256 hashes and reread from the local cache. The resulting 72 power values and both sets of fit contributions match the frozen record exactly. All four rebuilt reference operators have zero relative Frobenius difference from their archived matrices. The separate verifier also checks every portable geometry array.

On the Pro with one MPI rank and one OpenMP thread, building took 75.29 seconds and peaked at 13.38 GiB of resident memory. The separate replay took 13.68 seconds and peaked at 0.86 GiB. The 2.40 GB input transfer was excluded. Run `python verify_raw_mock1.py new-package replayed.json` to reproduce the acceptance check.

If all 499 evaluation runs had this same input size and timing, they would take 12.33 hours of sequential local computation and read 1.20 TB of catalogs. At the prior native bandpower-only timing of 38.32 seconds, 401 independent training rows would add 4.27 computation hours and 0.96 TB if each required all four fresh inputs. These are single-realization sizing estimates. Actual transfer, repeated random inputs, storage, integral-constraint work and failure rates need separate measurements. [Raw replay receipt](raw-mock1-acceptance.json)

Add `--competing-minima` to the replay command to report the interior minima reached by the nine existing starts for each measured quadrature and cut. The receipt reports the best fit's local curvature and the contrast, Δχ² and curvature of each substantially different alternative. On the public mock 1 fixture the optional diagnostics leave all original output fields identical. This finite search can miss local minima and the reported objective gaps are descriptive.
