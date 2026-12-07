# Hubify worker replay of the five-pair evidence

Hubify's draft worker at [93d8e403](https://github.com/houstongolden/hubify/commit/93d8e40346d42b52c6ce5bea4db0b16c2e365c1a) ran the earlier [five-pair analysis](../../checkpoint-04/REPORT.md) in local PostgreSQL 17.12 on the Pro. The harness pinned 23 inputs and the receipt hash. One granted process ran the analysis. A second granted process restored the exact bytes into a cold cache without running the stage again. An ungranted process received SQLSTATE 42501, and the ledger advanced through revision 3.

The verified output is the earlier ten-bank result. The terminal fourteen-bank result is archived one directory above. Node 26.8.1 is part of the exact receipt because the verifier includes its runtime version. The initial attempt with Node 26.7.0 correctly failed the byte comparison. This rehearsal used local PostgreSQL over a Unix socket. It did not test hosted Supabase access.

[Acceptance receipt](acceptance-receipt.json) · [Harness](acceptance.mjs) · [Verification wrapper](verify-receipt.mjs)
