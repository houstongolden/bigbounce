# Two-cap development estimator

Supply four local catalogues in a single realization's directory with the canonical cap/role basenames shown in mock1.manifest.json. The caller supplies their SHA-256 values and an already assigned realization ID. Duplicate keys, swapped paths, wrong known development digests and changing files fail the run. A digest binds bytes to a manifest. Authenticating an external manifest and the realization it names remains the custodian's responsibility.

Use Python 3.12 and the fit-dev MPI, pypower, Astropy, CAMB, NumPy and SciPy environment documented in ../fit-dev/building.md. Run at one MPI rank with one numerical thread. From this directory:

```sh
python -m unittest test_estimate
python estimate.py mock1.manifest.json --catalog-root /path/to/mock1 --output result.csv --check-mock1
```

The command checks all inputs before mesh assignment, then runs four native first-point reductions. Within each latitude, the two caps share one fitted bias and amplitude. The fit uses all nine bins each of P0 and P2 per cap, equal absolute residual weights, the four checksum-pinned development windows, fixed growth at z=1.491 and p=1.6. It uses the existing bounded, multistart CAMB model with the catalog estimator's auto shot subtraction. There is no empirical covariance or calibrated radial, angular or global integral-constraint term. The CSV contains the two fitted amplitudes, high then low. A partial computation cannot publish it. An identical retry is idempotent and a differing pre-existing file is preserved.

For released mock1, the acceptance check compares every count and mode multiplicity exactly, every bandpower, k, weight, normalization and shot level against fft-full.json (relative 2e-9, absolute 1e-7), and fitted amplitudes and biases against mock1-development-fit.json (absolute 0.003 and 1e-6). These tolerances were specified before raw replay. This development policy has no authority to choose external realization IDs, sign manifests or establish the final sky estimator.

## Released mock1 replay

All 72 measured powers matched the archived values exactly. The two fitted amplitudes were −40.571511 (high) and −50.856373 (low), giving high minus low +10.284862. The single-rank job took 38.32 s including SHA checks and model fitting, of which catalog loading and FFTs took 34.16 s. Peak process RSS was 13.58 GiB on macOS. Of 2,404,820,160 input bytes, 232,058,880 northern tracer bytes came from an existing verified file. The two randoms and southern tracer were restored from the public mock1 archive. Transfer time is excluded. These timings apply to this host and development fixture.

[Exact CSV](mock1-replay.csv) · [Checks, fitted values and resource measurements](mock1-receipt.json) · [DESI input URLs and file metadata](../pilot/results.json)

## Opt-in joint covariance development fit

A separate manifest version, `two-cap-joint-development/v1`, requires a local covariance package and its SHA-256. The original `two-cap-local/v1` continues to specify equal power weights. Both use the same pinned windows, native spectra, parameter bounds and CAMB conventions. Reproduce the measured comparison from this directory with the environment above:

```sh
python covariance_package.py synthetic-fixture/training.json /path/to/output-covariance.json
cmp /path/to/output-covariance.json synthetic-fixture/covariance.json
python estimate.py synthetic-fixture/fit.json --catalog-root /path/to/mock1 --output joint-result.csv
python covariance_replay.py /path/to/empty-replay-directory
python -m unittest test_estimate test_covariance
```

The training manifest declares its origin, ordered realization IDs and the digest of a rectangular CSV. Its 72 columns are low then high latitude, NGC then SGC, monopole then quadrupole and nine increasing native k shells (edges 0.002 through 0.020 in steps of 0.002 h/Mpc). Power is in (Mpc/h)³. Each row represents one complete independent training realization. The packager computes the centered, unbiased sample covariance in squared power units. It requires at least 73 realizations, finite data, full numerical rank and positive definiteness. The artifact binds the order, row digests and source digests. The reader rejects a reused training ID, an identical target bandpower vector even under a different label, and reordered or damaged packages. Related phases under different IDs and different bandpowers cannot be detected from these records alone. Custody must substantiate the declared independence.

The fit whitens all 72 power residuals with one Cholesky factor and jointly varies the two regional biases and two amplitudes. The nine deterministic starts use the existing polynomial model and analytic Jacobian. A second profile fixes high minus low to zero and varies both biases and a common amplitude. The CSV carries the two jointly fitted regional amplitudes. Standard error records both fit objectives and the covariance digest. The parameter search is bounded and multistart. The objective is conditional on the supplied covariance. Finite-training uncertainty, regularization and a distribution for the objective difference require separate calibration.

**Measured on released mock1.** The 384 independent Gaussian training vectors were generated separately from the mock1 spectra. Under that explicitly synthetic covariance, the raw catalog replay gave high minus low **−5.11459**. Setting just the latitude cross blocks to zero gave **−10.86029**. An identity covariance gave **+10.28486**, reproducing the previous development fit. A second optimizer using the explicit dense precision matrix and direct power prediction agreed within 0.00002 amplitude units. This sensitivity quantifies the effect of weighting a single development realization. It supplies neither an external mock covariance nor a sky inference.

[Training manifest](synthetic-fixture/training.json) · [Input vectors](synthetic-fixture/training.csv) · [Covariance package](synthetic-fixture/covariance.json) · [Measured comparison](synthetic-fixture/receipt.json)

## Export unfitted catalog bandpowers for a declared training set

Use a covariance-free two-cap catalog manifest for each authorized training realization. The native FFT and all four input checksum checks are identical to the fit path. The export stops before CAMB, window convolution, covariance loading or parameter fitting.

```sh
python estimate.py mock1.manifest.json --catalog-root /path/to/mock1 --export-bandpowers --output mock1-row.json
python covariance_package.py training-roster.json covariance.json
```

Each row includes the assigned ID, 72 labeled powers, canonical vector digest, exact catalog-manifest digest and four verified catalog digests. The acquisition digest pins the cuts, mesh, weights and shared reduction source. Use a roster with version `native-training-roster/v1`, the row's `measurement_policy_sha256` and `acquisition_sha256`, a provenance description, and an ordered `rows` array. Each entry supplies its expected `realization`, `catalog_manifest_sha256`, and `row` object containing its relative `path` and file `sha256`. File and ID order are declared by the roster. The covariance package retains this lineage. Existing CSV training manifests remain supported.

The native roster requires at least 73 distinct rows and a full-rank sample covariance. It rejects repeated tracers, duplicate IDs or bandpowers, misplaced coordinates and role swaps. Random catalogs may be shared within a cap. Joint fits reject a native training tracer also used by the target, even under a different ID. Shared parent phases or regenerated catalogs with different bytes still require external custody verification. Both exporters publish atomically, accept identical retries and preserve conflicting existing files.

[Acquisition definition](native-acquisition.json) · [All 72 released mock1 powers](mock1-native-bandpowers.json). All 72 independently checked archive entries matched exactly. The package assembly regression uses the existing 384 synthetic vectors with test-only row metadata and reproduces the frozen 72×72 matrix element for element. Only mock1 has been exported from raw catalogs here.
