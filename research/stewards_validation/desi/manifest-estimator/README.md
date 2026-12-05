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
