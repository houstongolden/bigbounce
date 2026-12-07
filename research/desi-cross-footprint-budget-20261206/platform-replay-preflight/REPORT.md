# Shared worker replay preflight and authenticated transport

A read-only Supabase inventory found no development branches for Hubify or BigBounce. The Hubify project uses PostgreSQL 17.12 and has a private research ledger and worker leases. The shared replay artifact table and private workspace schema are absent. The BigBounce project also uses PostgreSQL 17.12. It carries neither the Hubify research schema nor its worker roles.

At the previous Hubify worker revision, a local lease-only fixture reached the missing shared receipt write function after executing a stage. The fixed worker checks the table and exact read routine after verifying the worker identity. It also checks effective permission to call the exact write routine before claiming a lease for a pending run. A completed run can restore receipts with read permission alone.

Two PostgreSQL 17.12 fixture modes each passed nine Node tests and the existing 288-check DESI takeover. Six deliberately broken configurations produced no stage events, no generated checkpoint cache entries, no lease and no history changes. The checks covered a lease-only database, a missing table with existing functions, wrong-signature overloads for either function, and denied execute grants for either function.

A separate Pro loopback fixture authenticated three workers over TLS 1.3 with SCRAM on PostgreSQL 15.19. It verified the certificate chain, rejected a connection without the fixture CA, and checked each session principal at the server. The exact 14-bank DESI receipt moved to an empty cache without executing a stage. A worker authorized in a second lab did its own work for the same run identifier and receipt hash and was denied access to the first lab. The first lab's history remained identical. Temporary TLS private keys were removed after the fixture stopped.

The hosted Supabase pooler path remains an acceptance step on an isolated environment with its own three dedicated database accounts. The loopback test does not cover hosted routing, billing, or transport across separate physical hosts. No hosted schema, branch or authority was changed by this rehearsal.

[Worker draft revision](https://github.com/houstongolden/hubify/commit/f5ba803c6c5d8f9afea53b5409298fbfdc384b04) · [TLS receipt](acceptance-receipt.json) · [Fixture](acceptance.mjs) · [Runner](run-local-tls.sh)
