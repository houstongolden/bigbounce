# Custodian intake for the blinded DESI paint pilot

The frozen pilot uses shell 9, eight development mocks, two disjoint batches per mock, both footprints, and ten banks per footprint and batch. It measures paint noise and the stability of the cross-batch covariance diagnostic. Its design and sensitivity are recorded in the [pilot protocol](../cross-mock-pilot-diagnostics/REPORT.md) and [finite-batch calculation](../finite-paint-variance/REPORT.md).

## Ownership and inputs

The fleet director selects one custodian for the reserve comparison and one writer for the intake and paint worklist. The reserve custodian runs this tool in the private custody scope. The Pro analysis lane only receives blinded outcomes and the public receipt. Keep the worklist, reserve, key, source pins and logs containing origin paths in the private custody scope.

### Approve metadata before opening catalogue files

Freeze a roster of eight candidate realization IDs and approved North and South request digests. A request records source file names and expected hashes. It has no measured baseline yet. The roster has a `family` and a `candidates` array. Each candidate has a canonical integer `realization` and a `request_sha256` object keyed by `north` and `south`. The custodian matches this roster against the pinned reserve before scheduling download or baseline work.

```sh
python3 -B eligibility.py \
  --roster CANDIDATE_ROSTER --roster-sha256 ROSTER_PIN \
  --reserve RESERVE --reserve-sha256 RESERVE_PIN \
  --custody-key PRIVATE_KEY_FILE --private-out PRIVATE_ELIGIBILITY_PERMIT
```

The private permit binds the reserve and roster digests and all 16 request pins. Standard output reports a keyed commitment and request count without realization IDs. The baseline CLI requires the permit before it opens FITS files. Use the explicit released-reference mode only for the two pinned EZmock 1 controls. Keep the roster and private permit with the custodian.

Before using the tool, the reserve custodian attests that the pinned exclusion metadata covers the full sealed reserve for the named realization family. The allocation owner supplies the approved inventory and the pinned ledger of existing root seeds, including in-flight allocations. Use canonical source realization IDs in both files. North and South cap variants or reprocessed versions of the same source realization keep the same ID. Obtain all three expected hashes from the responsible owner through the existing custody handoff, and record their provenance before running. The tool checks the pins supplied to it. The owners establish that those pins designate the approved and complete metadata.

Expected private input shapes are:

| Input | Fields |
| --- | --- |
| Inventory | `family` and `development`, an array of exactly eight entries. Each has a canonical integer `realization` and `caps` with `north` and `south`. Each cap has `catalog_sha256` and `input_manifest_sha256`. |
| Reserve | Same `family` and a nonempty `realizations` array of canonical integer identities. |
| History | `namespace` equal to `desi-crossed-painter-root-seed` and a nonempty `seeds` array for that ledger. |

The same fixed painter family, source release, and cap definitions should be used across all eight mocks. The cap input manifest has to bind the exact QSO and LRG inputs, masks, randoms, painter revision, shell definition and toolchain. The catalogue digest identifies the primary cap catalogue. Matching input manifests or catalogue digests across entries are rejected. Any intentionally shared auxiliary input can still be referenced by multiple otherwise distinct cap manifests.

## Allocate and verify

After [generating the baselines](PER-MOCK-BASELINES.md), record the digest of each final cap manifest in the inventory. The allocator checks that the final inventory has exactly the previously approved IDs and reserve pin. For each cap it checks the original pinned request, the final manifest digest, the baseline input-request pin, and the unchanged contents of the approved request. Name the private files `REALIZATION-CAP-request.json` and `REALIZATION-CAP-cap.json` in the respective directories. A replacement candidate or source request requires a new reserve comparison and permit.

Use a fresh 32-byte key from the operating system's cryptographic random generator. Retain it with the custody record. Assign the seed interval through the same one-writer ledger before starting any worker. The tool computes a keyed permutation of the candidate identities, creates the exact 320-item worklist, and gives every job a distinct root seed. A pre-existing worklist is never overwritten.

```sh
python3 -B intake.py \
  --inventory INVENTORY --inventory-sha256 INVENTORY_PIN \
  --reserve RESERVE --reserve-sha256 RESERVE_PIN \
  --history HISTORY --history-sha256 HISTORY_PIN \
  --eligibility PRIVATE_ELIGIBILITY_PERMIT --requests-dir PINNED_REQUESTS \
  --cap-manifests-dir FINAL_CAP_MANIFESTS \
  --seed-start APPROVED_FIRST_ROOT_SEED --custody-key PRIVATE_KEY_FILE \
  --private-out PRIVATE_NEW_WORKLIST
```

Standard output is the receipt for the analyst. It contains the frozen layout and an HMAC-SHA-256 commitment to the versioned, canonical private worklist and all three source pins. It omits source identities, seeds, file hashes, and reserve membership. The custodian can replay the same pinned inputs and key to a new private path and compare the worklist and receipt byte for byte. An analyst without the key cannot independently verify the comparison. The receipt does not distribute or open any catalogue.

Before native painting, the worker must match the actual local input bytes against each approved cap manifest and confirm the cap, tracer and release lineage. After painting, independently bind the exact bank bytes to the allocated slot and verify the root seed, cap, batch, painter revision and draw fingerprints against the worklist and historical banks. Distinct file digests and seeds alone cannot establish independent draw lineage. Only then submit blinded shell-9 ratios and bank digests to the existing diagnostic. The intake script deliberately stops at metadata allocation.

## Rehearsal

Run `python3 -B test_intake.py -v` on the Pro or Air. The synthetic fixture checks every one of the 320 combinations. It also exercises reserve overlap, corrupted pins, duplicated cap digests, malformed inputs, seed reuse and overflow, commitment replay and redaction, private output permissions, and protection of an existing private worklist. The current receipt is for fabricated metadata. Production execution, real candidate acceptance, and the matched-mock results are still open.
