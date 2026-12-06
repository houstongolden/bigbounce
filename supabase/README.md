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

### Operator handoff for the December 4 figure release

The [deployment and private replay receipt](receipts/figure-authority-2026-12-04.json) pins both backend module hashes, the rollback source and the public projection. The provider classifies the site-serving `brilliant-panther-471` as **dev**. The provider-default production deployment, `diligent-wolverine-324`, is a different target. Always specify the verified site-serving deployment by name.

| Caller | Behavior and owner boundary |
|---|---|
| `tools/seed_paper_figures.mjs` | The legacy in-paper flow calls `figures:removeByPaper` before its `figures:upsertByOrdinal` loop. An invocation partway through that sequence must finish before fencing. |
| `tools/seed_paper_figure_candidates.mjs` | The candidate flow calls `figures:upsertByOrdinal`. No direct BigBounce caller of the single-row `figures:remove` mutation appeared in the audited code. All three deployed mutation handlers consult the server-side authority. |
| BigBounce CI, site builds, CLI and maintenance scripts | The source audit found no checked-in workflow launching either legacy seeder. The gallery build, historical HTML extractor, export and read-parity scripts do not call the three writes. Schema comments, release-history strings and command examples are not executions. |
| Hubify CLI, web and reproduction operations | The installed Hubify CLI 0.1.0 uses `functions/figures:listByLab` and `listByExperiment`. The Hubify web figure editor really calls `api.functions.figures.remove`, on the separate Hubify backend. It is not a caller of BigBounce's `figures:remove`. The Hubify CLI/repro source scan found no invocation of either BigBounce seeder. |

The scan matched literal mutation and seeder references in 1,616 canonical BigBounce and 645 Hubify code/config files, plus the visible code in the Pro's BigBounce, BigBounce lab, three repro, validation and two Hubify checkouts. Sparse checkouts establish only the files present. Manually entered Convex commands, private wrappers, deployed binaries on other machines, generated names and privileged bulk imports require operator confirmation. Zero figure mutations among 36 sampled legacy events and zero Supabase batch approval receipts are observations, not proof of a drained queue.

1. **Prepare without writing.** Pin release `7feb3c31067c1e710e1afc31ea30dc657168b71c` or an independently verified successor. Keep `FIGURE_BATCH_APPROVAL` unset. Distribute the versioned tools through the normal operator channel and obtain acknowledgement from owners of both seeders and any direct or bulk writer before selecting an activation window. The private replay used the existing snapshot, 63 rows over ten paper/status batches, with zero edits and unchanged row versions on retry.
2. **Drain and fence.** Operators suspend new legacy and Supabase batches and let every prior paper finish, including any prune-and-upsert loop. Record the current known-good static release. Re-run `node site/scripts/plan-figure-sync.mjs` against the named stores. If ownership or full parity is uncertain, stop here with Convex active. During the agreed window, set `FIGURE_AUTHORITY=supabase` on **brilliant-panther-471** first. The legacy server fence must precede enabling any Supabase writes. Verify the named server setting and deployed module hash. Run both updated seeders in plan-only mode and recheck source/target counts, digests, and the published sections. A differing candidate plan is not approval to apply it.
3. **Promote the reader, then resume operators.** Build the canonical site with `FIGURE_AUTHORITY=supabase`; leave conflicting legacy overrides unset. Compare the new release's actual serialized sections against the known-good release and confirm its source marker is Supabase. Promote that exact release and recheck the public page. Only then resume reviewed Supabase batches with a per-paper input digest, expected checksum and explicit retraction list.
4. **Abort or roll back.** Keep both writer paths quiescent after any failed check. Before a Supabase content write, restore the known-good website deployment, verify its Convex marker and rows, then unset the server fence on the same named backend and resume legacy operators. After a Supabase content write, first reconcile approved additions, edits and tombstones into the intended rollback store and verify complete parity; retain the last good static release until reconciliation succeeds. Never reopen competing writers. Rolling back the dormant guard code itself is independent: the pinned rollback source reproduced all 27 prior deployed bundle hashes.

The server fence and public cutover were not activated during this handoff.

### Verify the deployed gallery read mode

Run `python3 tools/figure-catchup/check_release.py supabase-verified-mirror` against the production gallery. Normal Vercel production builds read the current Convex writer and the Supabase projection. Only exact row parity selects Supabase for the published artifact. Drift or SQL outage serves the fresh Convex result; if the legacy read itself fails, the checked production build stops before publishing. A deliberate `FIGURE_INDEX_SOURCE=convex` build restores the direct reader. Intentional snapshot builds remain explicit. After a coordinated writer cutover, expect `supabase-primary`. The checker reads the existing gallery HTML anonymously and exits nonzero on fallback, missing metadata, a duplicate tag, or a mode other than the requested one. It reports build-time provenance. Detecting writes since that build still requires comparing the live stores.

The legacy source tag stays available. The new `bigbounce:figure-index-read-mode` tag also distinguishes explicit snapshot selection, a snapshot after a failed legacy read, and Convex after Supabase mirror drift or read error. Supabase authority continues to abort the build on an incomplete read.

### Exercise both figure seeders before transferring write authority

Both seeders accept `--paper SLUG`. Selecting the Supabase writer uses the same reviewed `sync_figure_batch` RPC for in-paper figures and candidates. Candidates also require the matching release witness. The default writer remains Convex. Deploy the additive figure batch generations migration after the existing figure identity migration, before accepting new SQL writes. It preserves existing checksums until the first mutation in each paper and advances the checksum even when deleting a row restores earlier content. Treat returned checksums as opaque. Removing a figure from an approved batch retracts it. Physical deletion invalidates outstanding approvals, and recreating a deleted SQL-native figure requires a fresh plan and receives a new identity.

Run `POSTGREST=/path/to/postgrest python3 supabase/tests/figure_seeder_entrypoints.py` with PostgreSQL server tools on PATH, Node supporting TypeScript imports, and a writable local temporary directory. This uses real PostgREST, both CLI entry points and a disposable PostgreSQL cluster. It exercises edits, retractions, retries, deletion, stale approval refusal, identity allocation and the existing concurrent retry tests. Production promotion and rollback still require the coordinated writer drain and final reconciliation above.

### Public Activity page

Migration `20261205201500_public_activity_snapshot.sql` adds the anonymous
`POST /rest/v1/rpc/public_activity_snapshot` read. The optional integer
`p_limit` defaults to 200 and is clamped to 0–300. The response contains
ordered milestone events and aggregate counts from the same database snapshot.
Paper events are limited to canonical paper slugs present in the papers table.
Milestone labels exclude prompts, claims and text notes, provider identities,
backup locations, and compute costs. Compute counts reflect recorded pod status.

With the normal Supabase configuration, the static site build reads that
projection for `/activity`. Each deployment reflects the records available at
its build time, ordered by their original event timestamps. An unavailable RPC produces an offline state. A valid empty
snapshot reports an empty timeline. The existing explicit `DATA_SOURCE=convex`
and `DATA_SOURCE=snapshot` options remain available.

Rehearse the migration with local PostgreSQL tools on PATH and
`POSTGREST=/path/to/postgrest python3 scripts/test-public-activity.py` from
`site/`. Add `VERIFY_ACTIVITY_PAGE=1` to verify the actual Next.js route
against the disposable gateway. Add `VERIFY_ACTIVITY_EXPORT=1` with
`VERIFY_ACTIVITY_PAGE=1` to exercise the production static export. The hosted
deployment order is migration,
anonymous API readback, then site release verification at `/activity`.

### Git-backed paper release imports

Three public paper releases were registered from the canonical Git bundles. Their
release PDFs matched the pinned source commits, the deployed repository revision,
and the served files byte for byte.

| Paper | Recorded release | Canonical bundle |
| --- | --- | --- |
| P1N | v1N.0.9 | [5ab0be6](https://github.com/Hubify-Projects/bigbounce/commit/5ab0be60857d4c63ed7fe8e9e973b5ec5fbd65bf) |
| P4′ | v4P.0.12 | [69e0080](https://github.com/Hubify-Projects/bigbounce/commit/69e00802167160645a73d6e4f0b096695a1c79fb) |
| AF | vAF.0.8 | [53b5039](https://github.com/Hubify-Projects/bigbounce/commit/53b50392d244298c6baf92aeeae597bac5c62ca2) |

The repair retains the original Git release dates, records the pinned
commits, updates the three PDF pointers, and leaves earlier versions in
history. These rows have no Convex ID. The publication board still requires
independent exact-version review and sign-off evidence. Research tracks
display the recorded release beside each paper. The Status page carries the
separate readiness estimates.

### Publication review evidence

The public Reviews page builds from the recorded Supabase paper versions and
`POST /rest/v1/rpc/public_publication_review_evidence`. The anonymous API
requires a publishable key. Pass `p_versions` as a map of registered paper
slugs to exact recorded version strings, or `null` for a paper with no known
version. The request accepts up to 40 slugs. The result contains the slug and
requested version, the number of imported automated review records, the number
with an explicit reviewed version, and the number that match the requested
version. Ineligible inputs yield no row. The page suppresses the table if the
response omits any requested paper or changes its selected version.

The projection excludes private colleague reviews, pasted reviews, reviewer
identities, notes, links and sign-off text. A version match records agreement
between the version strings. Exact PDF verification requires a separate
artifact receipt. Imported open-item counts and sign-off markers do not
establish publication readiness. The existing explicit Convex option still
opens the historical board. Snapshot mode reports that the evidence is
unavailable.

With PostgreSQL and PostgREST installed, run
`POSTGREST=/path/to/postgrest python3 scripts/test-public-publication-review-evidence.py`
from `site/`. Add `VERIFY_PUBLICATION_EXPORT=1` to verify the static Reviews
page during a Next.js build against the fixture gateway.

### Public paper review metadata

The site and paper API use automated-review history only. The PostgREST
reader requests the displayed columns explicitly, and the snapshot and
Convex rollback readers apply the same source filter. The public publication
counts continue to use the existing invoker RPC.

Deploy and verify the explicit-column site reader before applying
`20261206004127_limit_public_review_columns.sql`. On the released site,
check the paper and agent representations and the review evidence board.
After applying the migration, verify that the approved metadata query and
count RPC still work and that raw row reads, other review sources and
ungranted columns are inaccessible to both general reader roles. Confirm
service-role review operations retain access. A deployment that uses a
wildcard review query predates this database boundary and is not a
compatible rollback target.

Hosted verification after migration 20261206004127 preserved all twelve paper representations and the 212-record publication evidence response. The hosted anonymous reader excludes pasted review records and rejects wildcard and ungranted column requests.

The hosted activity-metadata grant migration is
`20261206004454_limit_public_activity_metadata.sql`. It preserves the public
portfolio and activity RPCs and limits direct general-reader access to the
columns those invoker functions need. Both hosted RPC responses matched the
pre-migration content exactly, and the dedicated service role retained its
operational access.

## Public compute observation

The default /status reader refreshes `compute_observation` from the browser and
only displays observations within 15 minutes. It displays the original observation timestamp. A missing, expired or malformed record is unavailable.
A valid record can establish zero registered running pods. Operator snapshots
and the Convex reader remain explicit rollback modes.

`node tools/pod_status_sync.mjs --supabase-observation` previews a fresh RunPod
read limited to the registered BigBounce IDs in `project-context/SSOT/compute-queue.json`.
The registry must be nonempty. Set `BIGBOUNCE_RUNPOD_ACCOUNT_ID` to the
verified owning account ID. A key for a different account is rejected.
An ambiguous or incomplete provider response aborts. Only the observation time,
running count and aggregate hourly rate reach the public role. Storage charges,
balance, pod IDs, job details and total spend are outside the projection.
Every registered pod must appear in the account inventory or have a recorded
stop time between its registered start and the observation. A missing pod with
unresolved lifecycle state makes the observation unavailable. A pod that
reappears is evaluated using its current provider state.
`--apply` explicitly publishes through the service-only
`record_compute_observation` RPC. Older and exact-time writes cannot replace the
current observation. The preview has no database write. Review the roster and
verify a named account before enabling a publisher.
