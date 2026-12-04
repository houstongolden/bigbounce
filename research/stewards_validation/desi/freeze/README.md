# Pre-access commitment verifier

This directory contains a verifier and ephemeral synthetic tests. It contains no scientific protocol, witness credentials, live receipt, timestamp, commitment, or held-out observations. Requires Python 3.11+ and the OpenSSL CLI. Run `python3 -m unittest -v` in this directory. The tests create and discard synthetic test keys and bytes.

## Custody and verification

Before first access, an independent custodian records a unique preregistered run ID and exact protocol digest in a separately controlled, append-only record. The custodian independently identifies the split, records the commitment’s order relative to release, and controls release of held-out observations. Its detached RSA or ECDSA SHA-256 signature covers the complete receipt. A custodian must reject a replacement commitment after locking the run, including reuse of an existing run ID. Provision the expected run ID and a trusted public key independently of the analyst’s files. The verifier provides no signing, dating, key-enrollment, registry or release mechanism.

For execution, supply the read-only estimator and dependency lock plus the public development and holdout *manifest files*. The holdout manifest must be a blinded commitment with no observations. It is hashed as opaque bytes. The verifier neither follows manifest references nor opens data files. Use immutable storage or a read-only execution snapshot for these inputs through the actual run. Disallow path replacement or post-check mutation between gate and execution. For multifile estimators bind the entire runnable bundle and its pinned dependencies.

```
python3 gate.py --run RUN_ID --witness-key trusted.pem \
  --receipt receipt.json --signature receipt.sig --protocol protocol.json \
  --estimator estimator.bundle --dependency-lock dependencies.lock \
  --dev-manifest dev.commitment --holdout-manifest holdout.commitment
```

The signed receipt requires the exact fields `version` (custody-receipt/v1), `run`, `protocol_sha256` and `custody_statement` (“protocol recorded before first holdout release”). The protocol requires version preaccess/v1 and binds artifact SHA-256 values, run identity, sample cuts and endpoints, data/random weights, bin edges and units, multipoles, mask, parameterization and prior parameters, statistic, comparison, threshold, Monte Carlo count and simulation rule. The synthetic test shows the complete schema. The verifier checks receipt signature, expected run, exact protocol bytes, required fields, distinct DEV and holdout manifest digests, and all four actual input digests on each invocation. Missing inputs, modified bytes (even JSON whitespace), and duplicate JSON fields cause rejection.

An authentic signature verifies what the witness attested. Chronology, exclusive custody, identity, one-time commitment, and prior non-access require independent operational evidence. A matching digest alone establishes byte identity. It cannot demonstrate disjoint catalogues, scientific validity, adequate mocks, one-time execution, correspondence between a written rule and estimator behavior, or availability of the analyst’s environment. Receiving a result from this verifier does not itself authorize an unblind.
