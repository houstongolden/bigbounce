# Verify bank receipts before releasing the blinded contrast

The [custody preflight](README.md) produces a private worklist and a receipt for the frozen 320-bank layout. This verifier connects the painted archives to that worklist and supplies the existing [blinded diagnostic](../cross-mock-pilot-diagnostics/REPORT.md) with computed ratios.

## Private verification

The single archive writer freezes a completion index after restoring or finishing all banks. The custodian checks its provenance and pins the exact bytes, along with the historical fingerprint ledger and the approved painter bundle. The bundle pin covers the worker code, environment and locked RNG configuration. The input-manifest pins cover the expected files, density inputs and cap selection. The custodian must establish which worker produced the index and verify actual input files and executed bundle where the jobs run. A claimed digest in metadata alone does not establish that provenance.

The completion index has the same `schema` and `commitment` as the allocated worklist and a `banks` array. Every bank entry supplies its `seed`, `label`, `batch`, `cap`, `bank`, `catalog_sha256`, `input_manifest_sha256`, `input_density_sha256` map, `painter_bundle_sha256`, `historical_fingerprints_sha256`, and `raw_sha256`. The historical ledger is an object with a nonempty `fingerprints` array. Every completion must match the same pinned ledger bytes before the verifier opens a raw bank. Each raw file is at `ARCHIVE/SEED/raw.json`. If an earlier index omitted the ledger digest, rebuild it from the original worker completion records. A bank with no recorded digest needs a new validated execution before acceptance.

Build the private completion index from the exact assigned bank directories.

```sh
python3 -B assemble_bank_index.py \
  --worklist PRIVATE_WORKLIST --receipt ALLOCATION_RECEIPT \
  --custody-key PRIVATE_KEY --archive ARCHIVE \
  --historical-sha256 HISTORY_PIN --painter-bundle-sha256 BUNDLE_PIN \
  --private-out COMPLETION_INDEX
```

The assembler validates the assigned receipt identities and pin claims under
the archive's writer lock and publishes a mode-0600 index atomically. Keep
that file in private custody. Use the emitted index SHA-256 as the completion
pin below. The verifier checks actual raw bytes, fingerprint disjointness,
closure, and the reduction. Custody receipts establish execution provenance.

```sh
python3 -B verify_banks.py \
  --worklist PRIVATE_WORKLIST --receipt INTAKE_RECEIPT --custody-key PRIVATE_KEY_FILE \
  --completions COMPLETION_INDEX --completions-sha256 COMPLETION_PIN \
  --historical HISTORICAL_FINGERPRINTS --historical-sha256 HISTORICAL_PIN \
  --painter-bundle-sha256 PAINTER_BUNDLE_PIN --archive ARCHIVE > BLINDED_MANIFEST
python3 -B ../cross-mock-pilot-diagnostics/pilot-diagnostics.py BLINDED_MANIFEST
```

Verification covers the keyed commitment, exact slot layout, completion coverage, approved input and bundle digests, raw byte hashes, footprint, seeds, the nine shell coordinates, the frozen QSO/LRG row order and closure thresholds. It rejects a duplicate among the 80 recorded draw fingerprints per bank or any overlap with the pinned historical ledger. Fingerprint checks establish disjoint recorded draws. Their interpretation still depends on the painter's fingerprint definition and the recorded RNG configuration.

For each bank, take the mean of shell 9 cells in each frozen rectangle, 48 QSO by 24 LRG and 32 QSO by 32 LRG. The rectangles share the 32 by 24 intersection. Keep the same ten banks paired and take the log of the ratio of their across-bank sample standard deviations. A missing bank, failed check, or degenerate SD yields no manifest. The output is for the blinded analyst through the custody handoff. It contains raw-bank digests and derived ratios under blind labels. Keep the private seed-to-label mapping outside the analysis lane. Review disclosure risk before wider publication.

## Rehearsal and released replay

The synthetic CLI exercises the complete 320-slot contract and feeds the output directly into the existing diagnostic. Tests reject tampered pins and artifacts, misassigned completions, missing or duplicated banks, a reused historical draw, an altered shell grid, and invalid closure or variance. A missing final archive emits no partial result.

A separate replay checked both sets of 40 released EZmock 1 bank receipts and raw files against the pinned reductions, and recomputed all 160 shell-9 prefix means using compensated summation. The resulting SD ratios were 1.009970708010233 (North) and 0.8939436767805989 (South). They agree with the archived ratios within 4×10⁻¹⁵. All 6,400 fingerprints were distinct across these two archives. Two executions produced the same JSON bytes. These are replay checks on one catalogue realization.

```sh
python3 -B test_intake.py -v
python3 -B test_verify_banks.py -v
python3 -B replay_public_banks.py \
  --north-banks NORTH_ARCHIVE_DIR --north-reduction ../north-tranche/reduction.json \
  --south-banks SOUTH_ARCHIVE_DIR --south-reduction ../public-tranche/public-tranche-reduction.json
```

The two released archive files are [North](../north-tranche/north-banks.tar.gz) and [South](../public-tranche/public-tranche-banks.tar.gz). The [replay receipt](released-replay.json) records the measured values. The real 320-bank worklist and new mock outcomes remain outstanding.
