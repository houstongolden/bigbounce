# Lean certificate for the archived DESI directions

The statement in `Challenge.lean` fixes the two lists used by the DESI
directional-average demonstration. The certificate proves that the
lists have no duplicates and contain 12 and 36 representatives for
squared lattice radii 10 and 214. It proves both directions of membership
for all integer triples with first nonzero coordinate positive. A final
clause proves that exactly one of a nonzero vector and its antipode has
that sign convention.

`Solution.lean` bounds all coordinates explicitly. A coordinate with
absolute value at least 4 or 15 would contribute a square larger than
the corresponding radius. Kernel-checked finite decisions then cover
the resulting coordinate cubes. The proof uses Lean's usual
`propext`, `Classical.choice`, and `Quot.sound` axioms. There is no
native evaluator assumption or admitted step in the solution. The
challenge uses a placeholder to state the proof obligation.

`check_binding.py` hashes the 96³ and 128³ experiment archives and
independently checks that both embed the same direction lists as the
challenge and solution. The bound and certificate concern the periodic
lattice and archived directions. The catalogue estimator, the transfer
curves, the continuum window, and observational inference require
their separate validation evidence.

## Reproduce

Run `python3 check_binding.py MESH96.json MESH128.json` against the
archived experiment output. For proof replay, use the offline Linux
worker with the producer at
[Hubify PR #115](https://github.com/houstongolden/hubify/pull/115)
and the existing Lean export comparator. Pin the supplied source
hashes and Lean 4.36.0 executables before production. Register theorem
`desiShellCertificate` and allow only `propext`, `Classical.choice`,
and `Quot.sound`. The registered challenge digest is distinct from the
solver export digest. Send the finished exports to an independent
comparator so source production cannot attest to its own result.

The runner used an offline Debian 13 ARM64 virtual machine on the
Pro. Its scratch workspace was separate from the DESI catalogues.

## Verified results

The offline comparator accepted the certificate in Lean's hardened and
default kernels, lean4lean, nanoda, con-leche, and con-ron.
The two solution exports were byte identical. Replacing the challenge's
low-shell count of 12 with 11 caused the comparator to reject the
changed declaration. The challenged statement, solution, and both
compressed exports are preserved here. Decompress the NDJSON before
hashing it against the [comparator receipt](comparator-receipt.json).

The logged verifier receipt was also recorded under separate worker and
verifier identities in a disposable PostgreSQL fixture. Tests covered
a stale worker lease, duplicate checkpoint submission, direction changes,
and read-access revocation. This checked the gateway without provisioning
a hosted research run.
