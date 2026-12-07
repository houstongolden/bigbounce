# Lean check of the finite scalar gap obstruction

For rational nonpositive coupling g, strictly positive squared mass y, and
any finite collection of nonnegative rational quadrature weights w and squared
radii x, the Lean theorem proves

    g × sum(w × x / (x + y)) ≠ 1.

The proof shows each denominator and numerator has the required sign, sums the
nonnegative terms, and rules out a positive unit result after multiplication by
g. It includes empty or zero-weight quadrature and zero coupling. This checks
the finite rational sign argument used in the Paper 1A scalar discussion.
The continuum integral, convergence of quadrature, the massless case, and the
physical derivation of the coupling sign remain separate. The earlier
[compact-profile calculation](../RESULTS.md) and
[matched-regulator proof](../matched/RESULTS.md) supply their own analytic and
numerical evidence.

## Packaged replay

Hubify's locally built CLI installed Reproduce & Verify v0.3.0. The installed
producer generated both exports in a non-root Bubblewrap process inside an
offline Debian 13 ARM64 guest on the Pro. The solution export was generated
twice with identical bytes. Lean paranoid, Lean default, lean4lean, nanoda,
con-leche and con-ron accepted the pinned challenge and solution. The guest
service recorded 15.23 seconds and 373.8 MiB peak memory for production,
replay, verification and both negative controls together. No GPU was used.

The comparator rejected a different theorem type with the same name. It also
rejected the unchanged proof when Classical.choice was removed from the
allowlist. The accepted policy lists Classical.choice, Quot.sound and
propext. The challenge source's intentionally unproved target is distinct
from the checked solution.

The archived receipt pins the module producer, inputs, exports, verifier
configuration, toolchain and negative outcomes. The [exact evidence archive](exact-evidence.tar.gz) contains both NDJSON exports,
producer receipts, the accepted verifier receipt, and both rejection receipts.
The [standalone verifier receipt](verified.json) keeps its original guest bytes. Reconstruct the fixture on a prepared
offline Debian guest with the [Hubify Linux proof runbook](https://github.com/houstongolden/hubify/blob/1e0d0435a7f0482b8dd78191ee6eae4c10042991/docs/research-proof-linux-acceptance.md).
Install the pinned Reproduce & Verify module, place the five tools referenced
by the scripts in tools, stage the trusted Lean archive as lean.zst, and stage
the sources in lean as challenge.lean, solution.lean and wrong_statement.lean.
A bounded systemd unit runs worker.sh through accept.sh from the read-only
fixture mount. Compare its JSON receipts with receipt.json. To reproduce the exact
export bundle, use accept-bundle.sh as the fixture's accept.sh. It prints the
compressed evidence bytes and their SHA-256 on the guest console.
