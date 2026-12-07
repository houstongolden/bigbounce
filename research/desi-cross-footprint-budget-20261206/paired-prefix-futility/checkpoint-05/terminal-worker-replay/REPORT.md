# Hubify worker replays the terminal DESI allocation experiment

On the Pro, the Hubify worker draft at 93d8e403 ran the terminal seven-pair DESI archive in a local PostgreSQL 17.12 fixture. The worker pinned 31 inputs and the Node 26.8.1 executable. One granted worker ran the 14-bank reduction and persisted its verified bytes. A second granted worker began with an empty cache and restored exactly the same receipt without starting any stage. A third identity without a lab grant was denied with SQLSTATE 42501. The stored event revisions were 1, 2 and 3.

This exercises the real runner and its PostgreSQL artifact store. Hosted Supabase access remains a separate acceptance check. The terminal evidence comes from public DESI EZmock 1 and carries the limits in the [science report](../REPORT.md).

[Acceptance receipt](acceptance-receipt.json) · [Worker harness](acceptance.mjs) · [Verification wrapper](verify-receipt.mjs)
