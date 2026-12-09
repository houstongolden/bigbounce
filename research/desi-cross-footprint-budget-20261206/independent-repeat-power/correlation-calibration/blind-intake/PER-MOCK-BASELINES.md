# Generate independent FFT baselines for authorized DESI mocks

Generate each cap baseline after the [metadata eligibility check](README.md#approve-metadata-before-opening-catalogue-files) and before allocating any paint banks. Start from the custodian-approved realization and cap, four FITS hashes, and two density-curve hashes. The request has the same `schema`, `family`, `realization`, `cap`, and `files` fields as the [paint input manifest](PAINTER-WORKLIST.md). The generated manifest adds the baseline. The pinned inventory and the worklist use the digest of that final manifest.

## Calculation

The high-latitude 96-grid baseline orders the cross QSO × LRG, uses the same cuts and weights as the painter, and uses the same TSC assignment, interlacing, periodic geometry, and nine shell edges as the released development run. Compute each tracer's alpha from the weight sums of the verified data and random files. One FFT path asks native pypower for the unnormalized real cross-monopole with shot-noise subtraction disabled. The other builds the weighted data-minus-alpha-random modes from the data and random meshes and performs the compensated cross and shell average explicitly. The two paths share catalogue selections and mesh conventions.

Require identical mode counts, the frozen manual shell coordinates, native coordinates within relative tolerance 10⁻¹³, finite positive alphas and native normalization, and a peak-normalized raw-monopole discrepancy below 10⁻⁹. The final manifest binds the exact four spectra-input digests and retains the shell values, mode counts, normalization, alphas, closure evidence, and the source request and executable bundle pins. Leave the baseline fixed while comparing paint banks for the same mock and cap.

## Run

Prepare the native bundle and one-rank Open MPI environment from the [paint worklist instructions](PAINTER-WORKLIST.md). For this stage use the [updated mesh module](../../../../desi-external-radial-20261206/mesh_replay.py) at `radial/mesh_replay.py` and include its hash in the bundle manifest. Freeze the input request and verify its expected digest separately.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B make_baseline.py \
  --inputs INPUT_DIRECTORY --request CAP_INPUT_REQUEST --request-sha256 REQUEST_PIN \
  --bundle BUNDLE_ROOT --bundle-manifest BUNDLE_MANIFEST --bundle-sha256 BUNDLE_PIN \
  --eligibility PRIVATE_ELIGIBILITY_PERMIT --custody-key PRIVATE_KEY_FILE \
  --output PRIVATE_NEW_CAP_MANIFEST
```

Retain the original catalogue manifest lineage and receipt. The generator refuses to overwrite an existing output. A disagreement between the independent calculations produces no cap manifest.

## Released regression

The replay uses the approved public EZmock 1 files and the pinned [archived baseline](../../../../desi-placement-mesh-20261206/meshes.json) as a comparison target. For these two pre-pinned requests, replace `--eligibility` and `--custody-key` with `--released-reference-replay`. Neither the archived spectrum nor its alphas enter the newly generated baselines. The [comparison script](compare_development_baselines.py) checks both generated caps against the published fields and calls the paint worker's input binder on the generated manifests. Tests exercise disagreements in modes, shell coordinates, normalization, alpha, and raw values.

The exact [North](released-ezmock1/north-request.json) and [South](released-ezmock1/south-request.json) control requests are included. The released replay flag is restricted to those digests. A South CPU replay through that flag reproduced the prior cap manifest byte for byte. Intake checks the continuity of the resulting approved metadata. Custody provenance for the worker and its generated baseline still belongs in the private receipt.

```sh
python3 -B test_make_baseline.py -v
python3 -B compare_development_baselines.py \
  --inputs RELEASED_INPUT_DIRECTORY --north GENERATED_NORTH --south GENERATED_SOUTH \
  --released ../../../../desi-placement-mesh-20261206/meshes.json
```

On one Pro CPU rank, North took 31.65 seconds and South took 18.77 seconds. The native and manual raw monopoles differed by at most 1.78 × 10⁻¹² of the native peak in North and 5.55 × 10⁻¹³ in South. All 18 manual shell values and the four alphas matched the released archive exactly. Both new manifests passed the paint input binder, and a second comparison produced byte-identical JSON. The [replay receipt](development-baseline-replay.json) records both cap checks.

This regression exercises one mock realization. The custody-approved independent-mock pilot remains outstanding.
