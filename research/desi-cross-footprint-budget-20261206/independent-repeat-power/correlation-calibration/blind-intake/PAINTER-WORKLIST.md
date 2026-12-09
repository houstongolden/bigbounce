# Run an allocated DESI paint bank from bound native inputs

The [intake](README.md) binds an approved mock and cap to each work item. The [bank verifier](BANK-REPLAY.md) expects the resulting archives. This worker connects those two steps to the native painter for a single assigned bank.

## Inputs to prepare

The custodian prepares a private cap manifest with the intake schema, canonical realization family and identity, cap, and six file roles. These roles are `QSO_tracer`, `QSO_random`, `LRG_tracer`, `LRG_random`, `QSO_density`, and `LRG_density`. Each contains a path relative to the input directory and a SHA-256 digest. The worklist's `catalog_sha256` is the primary LRG tracer digest for the cap. The manifest also carries the independently calculated, normalized 96-grid baseline for those exact four FITS files. Its `baseline` object holds `spectra_inputs_sha256` for the four FITS roles, two `alpha` values, `baseline_raw`, `baseline_peak`, `mode_counts`, and `k`. The worker checks the input hashes and recomputes native baseline closure against this pinned reference before accepting the output. The density curves remain fixed between the compared arms.

Prepare the painter from the [archived bundle recipe](../../../paired-prefix-futility/prepare-replay.sh). Stage the new [allocation module](../../../../desi-radial-allocation-20261206/allocation.py) at `painter/allocation.py` in an isolated bundle root alongside the existing `radial`, `native` and `fit-dev` directories. The bundle manifest includes `python_sha256` for the resolved interpreter and a `files` array of all staged local Python sources with relative paths and hashes. Use a dedicated checked Python environment with the approved pmesh, pypower, NumPy, and Open MPI libraries. Record the dependency versions, library digests and activation in the custody record. The file check binds staged sources and the interpreter. It is not a transitive binary attestation for dependencies installed outside the bundle.

## Paint and verify

Pass the private worklist, receipt and key, bound cap inputs, approved bundle and pin, and a pinned flat historical `fingerprints` ledger. Include all earlier independent banks there. The archive directory is private and has one writer. Use the archived single-rank, single-thread configuration.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B paint_work.py \
  --worklist PRIVATE_WORKLIST --receipt INTAKE_RECEIPT --custody-key PRIVATE_KEY \
  --inputs INPUT_DIR --manifest CAP_MANIFEST --seed APPROVED_SEED \
  --bundle BUNDLE_DIR --bundle-manifest BUNDLE_MANIFEST --bundle-sha256 BUNDLE_PIN \
  --prior FINGERPRINT_LEDGER --prior-sha256 FINGERPRINT_PIN --archive PRIVATE_ARCHIVE
```

Use `--preflight-only` to test the worklist, source files and executable binding without importing the painter. A full invocation checks the prior draw ledger, invokes the common calculation with the allocated seed and pinned baseline, and writes `raw.json` and `completion.json` to the same seed directory. It refuses to overwrite a completed bank. Independently verify and pin the completion index using the [bank replay contract](BANK-REPLAY.md) before releasing the blinded manifest. A future pilot also needs independently generated and signed-off baselines for the new realizations. This worker validates supplied baselines. It does not generate those upstream baselines.

## Verification

The synthetic file-binding tests cover inaccurate FITS and executable digests, a cross-catalogue baseline and invalid work authorization. The released development replay uses the archived South input files, reference, original seed and prior draw ledger. It is a reproducibility control, with the original bank as its target. It contributes no additional independent bank to the pilot.

On the Pro, the worker bound all six input files and ran one South bank for the published seed 2026121201. The 13,824 shell values and 80 draw fingerprints matched the released bank exactly. The native baseline residual was zero and bilinear closure was 5.20 × 10⁻¹⁵. Painting and verification took 119.9 seconds on one local CPU rank. The archive JSON digests differ because the replay records new timings and uses canonical serialization.

The verified runtime used Python 3.12.12, NumPy 2.5.5, SciPy 1.18.1, pypower 1.0.0, pmesh 0.1.58, mpi4py 4.1.2 and Open MPI 5.0.11. The loaded MPI distribution's library digest was `e3ab024a4a48bd85b5b7f887bf26a33f56189d6df0352f2185ae0662ce02cccf`. See the [native replay receipt](development-paint-replay.json) and [archive comparison](compare_development_paint.py).
