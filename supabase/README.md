# BigBounce Supabase (Postgres + PostgREST)

Replaces Convex as the site's data store. Schema: `migrations/20261130000000_init.sql`
(translation of `convex/schema.ts`; snake_case tables, `convex_id` keeps the legacy id).
Anon may SELECT everything except `chat_messages` and `page_views`; writes need the service role.

## Local (no Docker)
```
site/scripts/supabase/local-up.sh     # Postgres :54329, PostgREST :3001, prints service key
site/scripts/supabase/export-convex.mjs   # refresh snapshot from Convex (read-only, optional)
SUPABASE_REST_URL=http://127.0.0.1:3001 SUPABASE_SERVICE_ROLE_KEY=... node site/scripts/supabase/import.mjs
site/scripts/supabase/local-down.sh
```

## Hosted project
The production site reads hosted Supabase. The public papers API identifies the source for each paper under `live.source`. For an explicitly authorized new deployment:
`supabase link --project-ref <ref> && supabase db push`  (or `psql "$DB_URL" -f migrations/20261130000000_init.sql`),
then run `import.mjs` with `SUPABASE_URL` + `SUPABASE_SERVICE_ROLE_KEY`.

## Env vars
- `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` — site reads
- `SUPABASE_SERVICE_ROLE_KEY` — server-side/agent writes only; never ship to the browser
- `SUPABASE_REST_URL` — override REST base (e.g. `http://127.0.0.1:3001`); otherwise `SUPABASE_URL/rest/v1`

## Not snapshotted
`galaxies`, `spectral_results` (bulk), `chat_messages`, `page_views` (private). `activity_feed`
export is capped at 5000 rows. Empty in Convex: tasks, pipeline_state, reviews, models, checklist_items, mcmc_status.

## Figure index and writer migration

The two figure seeders still write to Convex. The default figure build therefore reads `figures:listAll`. The gallery, Explore count and site search use that same generated index. Candidate figures retain their status and retracted figures are omitted. The gallery reports the build source in `meta[name="bigbounce:figure-index-source"]`.

For a **guarded shadow build**, set `FIGURE_INDEX_SOURCE=supabase`. The build reads the authoritative Convex rows and all PostgREST pages, comparing logical identities, Convex IDs, status, version, timestamp, URLs, captions and labels. An exact match selects Supabase. Drift or a failed mirror read retains the current Convex result. An unavailable authoritative source uses the committed snapshot and labels it accordingly. Production figures stay on the legacy default while the seeders write there. `FIGURE_INDEX_SOURCE=convex` explicitly rolls back; `FIGURE_INDEX_SOURCE=snapshot` chooses the offline fixture. Each choice applies only to figures.

Run `node --test site/scripts/sync-figure-index.test.mjs` for paging, retraction, identity and fallback checks. Run `node site/scripts/plan-figure-sync.mjs` with the public Supabase URL and anonymous key (or local PostgREST override) for a **read-only** receipt. It returns 0 for equality and 2 for differences. The receipt records source/target SHA-256s, counts and keyed actions. An absent row requires review. A restored or re-seeded identity is distinguishable from an update. No database records are edited by either command.

On 2026-12-04 the hosted and Convex source digests matched at `4b5381462d585ae3de259351b46b931a6acb298b447b55f81229ad2208da712f` for 63 rows (37 in-paper, 26 candidate). The legacy, guarded Supabase and snapshot runs generated identical displayed sections under SHA-256 `f0520827e14db8b8de69c14410e7e7b49bb4de40672ff70d89addc6cc41ed6a8`. These receipts cover that capture only.

**Next writer steps.** The in-paper seeder `tools/seed_paper_figures.mjs` prunes one paper's in-paper rows before upsert. The independent `tools/seed_paper_figure_candidates.mjs` owns candidates. Capture each intended complete batch, explicitly binding paper, status class and expected previous checksum. Use a single source owner and a service-role transaction with a unique logical key (paper slug, ordinal), validation of the previous checksum, and explicit retraction of approved missing rows only inside that batch. Confirm a failed or repeated batch leaves the prior valid release intact. Exercise addition, edits, retraction, restoration and concurrent writer conflict in disposable Postgres; prove parity over actual subsequent reseeds before retiring the Convex guard. Source backups and the existing seeders remain available. The current Postgres schema has a unique Convex ID but only a non-unique paper/ordinal index.

**Other dependencies.** Paper versions and external reviews already have an independent Supabase adapter behind the public papers API. The activity, paper-state, readiness, publication-status and pod helpers still contain legacy readers or static fallbacks; the two figure write tools, other operations writers and archival exports require their own ownership review. The public explorer migration does not retire Convex.

### Opt-in transactional figure seeding

Install `20261204090000_figure_batches.sql` on a disposable database first. If existing (paper_slug, ordinal) duplicates block the unique index, inspect the originals before retrying. Both existing seeder entry points now accept `FIGURE_WRITE_SOURCE=supabase`, `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY`. Candidate generation on this path resolves the current version from PostgreSQL and requires the independent comparison described below. By default the Supabase path only plans. Each JSON receipt prints the paper, writer kind, source-input SHA-256, database-state checksum and all absent ordinals. The database checksum includes both figure classes and previously retracted records.

After reviewing the input and every absence, set `FIGURE_BATCH_APPROVAL` to a JSON file shaped like `{"candidate":{"paper-1b":{"input":"<input>","expected":"<expected>","retract":[]}}}`. Include every selected paper. Each paper commits separately. A changed input, stale checksum, different absence list, overlapping writer or implicit restoration aborts the affected paper. Exact retries after commit return the previous result while the resulting paper state still holds. Retractions retain rows. Existing legacy identifiers are preserved; new PostgreSQL-only figures get a pg-prefixed ID. The receipt table is service-role-only. Run the existing public read parity check before changing the reader.

To resume Convex seeding, unset the writer and approval variables. After an actual PostgreSQL write, reconcile any changed rows and retractions before resuming Convex as authority. Switching the environment alone cannot replay those changes. This migration ships the capability; hosted installation, writer activation and public read-source cutover are separate operations.

### Candidate paper-version preflight

Before any candidate plan or apply, supply a trusted read-only comparison through `FIGURE_VERSION_COMPARISON`. Its JSON fields are `source` (exactly `papers:listAllPaperStates`), `observedAt` (UTC time of the authoritative read) and `papers` (its returned array with slug, currentVersion, lastUpdated and sitePdfPath). Capture that response separately from the writer in a trusted process. A witness is usable for fifteen minutes, including during apply; never renew its timestamp without a new read. This clock and file are the operator trust boundary. Version authority remains external during migration; the opt-in seeder itself requires no Convex client, URL or request. This verifies a bounded observation, not transactional synchronization with subsequent publication.

Postgres has no papers.current_version column. Compare the entire per-paper history by publication datestamp then source created_at (epoch milliseconds), against the unique paper row's PDF and independent comparison. This differs from sorting by mirror insertion time or lexicographic version. Unparseable datestamps, top ties, truncated history, absent papers, expired evidence and any mismatch stop all candidate preflight before any batch RPC. Legacy Convex selection retains its existing fallbacks.

Hosted read-only comparison on 2026-12-04 covered all six manifest slugs and 823 total version rows. Four matched. PostgreSQL identified paper-1b as v2B.0.23 (authority v2B.0.25) and paper-2 as v1.7.130 (authority v1.7.131). The full candidate run must therefore refuse to plan or apply until the version histories and paper release pointers have been reconciled. No figure or version rows were changed by this check. Run `node --test tools/candidate-versions.test.mjs` locally.

### Serving the existing release with Supabase as figure authority

The normal prebuild and predev generator accepts `FIGURE_AUTHORITY=supabase`. In that mode PostgREST alone supplies figure records. A missing or incomplete authoritative read fails the build before the generated module is replaced. The prior successful static deployment continues to serve. An unavailable Convex source has no effect. With the authority setting unset, `FIGURE_INDEX_SOURCE=supabase` still performs the original two-provider shadow check and the default remains Convex.

The same authority setting selects Supabase in both seeders and rejects an explicit legacy writer. Set it on the **Convex server** to fence all three existing mutation entry points (upsert by ordinal, removal by paper, and individual removal), including calls from older clients. Deployment of the guards and setting their values are separate operations. Both seeders can still prepare Supabase plans without approval. A new approval is necessary for content changes.

Before activation, stage the reviewed seeder for each operator, deploy the Convex guard code with its default unchanged, allow in-flight legacy paper batches to finish, then coordinate the legacy server fence and operator settings. Recheck exact stored parity and the published figure projection after fencing. Promote a verified static release built with Supabase authority; retain the previous deployment for rollback. Do not reopen old writes after a Supabase content change until both sides are reconciled. Operator bulk imports with database administrative privileges are outside the application guards. Existing raw snapshots, backup tools and the other paper metadata sources have separate ownership.

On December 4, a live read compared all 63 normalized rows, including identities and timestamps, SHA-256 `4b5381462d585ae3de259351b46b931a6acb298b447b55f81229ad2208da712f`. The exact sections serialized in the production gallery HTML matched the independent Supabase build under SHA-256 `7264602d31219076eb7da4121a2ab14b9dba4371551716473a89c1ff12e32567` with an unreachable Convex URL and zero calls to it. A disposable PostgreSQL replay of these same 63 records across ten scopes changed zero rows or row versions and every exact retry succeeded. No candidate or in-paper reseed was applied to production.
