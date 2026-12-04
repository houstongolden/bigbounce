# Hosted review operations rehearsal · 4 December 2026

The BigBounce Supabase database executed the staged review RPC from [canonical #29](https://github.com/Hubify-Projects/bigbounce/blob/21b244a009a1e4be0868f5424b21ba34f5a04a56/mcp/bigbounce-mcp/staged/review-operations.sql) inside an explicitly rolled-back transaction. It exercised the existing hosted schema and database roles. Authentication used transaction-local claims for synthetic subjects. The SQL contains no credentials, real operator identities, project connection string or science record contents.

The [exact synthetic harness](ops29-rehearse.sql) substitutes rollback for the staged installation's final commit. It inserts negative fixture IDs explicitly to avoid advancing production identity sequences. Four separate subjects receive one capability each and a fifth has none. Checks cover anonymous access, cross-capability denial, direct table update denial or RLS filtering, both read operations, audit, both closures, retries and stale conflicting writes. Failed assertions raise SQL errors. With an authorized target already linked, the invocation was `supabase db query --linked -f ops29-rehearse.sql`. This receipt reflects database permissions under simulated claims; it does not exercise JWT issuance or transport through PostgREST.

The [raw CLI receipt](ops29-receipt.json) records the final query **after rollback**: zero synthetic findings or caveats, 115 findings, 10 caveats. Both the proposed review RPC and its capability-grant table were absent. The existing staged caveat reader was a dependency. This rehearsal did not install the proposed operation or change production routing.

| SHA-256 | Artifact |
|---|---|
| d203dd3459c14005cae10773e43417470306ec9cfe3ea32a13025705d9957153 | Canonical staged SQL at the linked commit |
| ebc6a0e10cbd872d04d45d34a0009d086809d48a250c61a5b4e55cb71866aba6 | Exact executed SQL, including synthetic subjects |
| f3a3e22d354515943502640f21a9ea5441960d675d64c3216ec2b8526961889d | Raw post-rollback CLI receipt |
