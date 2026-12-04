# bigbounce-mcp

Local MCP server exposing Bigbounce paper-orchestration state to Claude Code, Codex, Cursor, or any other MCP-aware agent. Phase 2 of the data-model rebuild ([DATA_MODEL_ARCHITECTURE.md](../../project-context/DATA_MODEL_ARCHITECTURE.md)).

## What it does

The 11 tools use Convex by default. The version writer has a separately staged SQL provider. The public portfolio site reads SQL working state.

| Tool | Purpose |
|---|---|
| `bigbounce_list_papers` | Cross-paper dashboard with computed-readiness state |
| `bigbounce_get_paper` | Full state for one paper |
| `bigbounce_list_open_findings` | R-round work queue |
| `bigbounce_truth_audit_finding` | Apply truth-audit verdict (VERIFIED/FALSIFIED/STALE/OUT-OF-SCOPE/OPINION) — required before close |
| `bigbounce_close_finding` | Atomic finding closure with explicit closureStatus enum |
| `bigbounce_bump_paper_version` | Record working version metadata and optional PDF pointer |
| `bigbounce_list_pathc_caveats` | Per-paper deferral list |
| `bigbounce_close_pathc_caveat` | Close a caveat with explicit closureMethod enum (⚠️ flags caveat-as-closure anti-pattern) |
| `bigbounce_list_pods` | RunPod lifecycle + cost accounting |
| `bigbounce_get_external_review_prompt` | Dynamic copy/paste prompt for Houston's external review |
| `bigbounce_list_tasks` | Cross-paper open work queue |

## Install

```bash
cd mcp/bigbounce-mcp
npm install
npm run build
```

## Configure

The repo root has `.claude/mcp_servers.json` already wired. Set `CONVEX_URL` to your Convex deployment URL (after Phase 1 deploy lands):

```bash
export CONVEX_URL="https://your-deployment.convex.cloud"
```

(or put it in `bigbounce/.env.local` — the existing keys file).

## Tool catalog

See `src/index.ts` `TOOLS` array. Each entry has name, description, JSON-schema input, and handler. Tool descriptions are pulled into Claude Code's tool-discovery UI.

## Why MCP and not direct Convex calls

Three reasons:
1. **Tool-discovery for any agent.** Claude Code, Codex, Cursor all consume MCP. One server, multiple front-ends.
2. **Auth + transport boundary.** Agents call `bigbounce_close_finding` not raw Convex; server enforces the closureStatus enum + verdict-first ordering centrally.
3. **Future-proof.** Adding a new tool = one entry in `TOOLS` array. No agent-side schema synchronization.

## Phase 3 follow-up

Once this is deployed and tested, Phase 3 of the rebuild wraps these tools in higher-level skills (`/bigbounce-status`, `/bigbounce-r-round`, `/bigbounce-close`, etc.) in `bigbounce/.claude/skills/`. The skills auto-load with the project.

## Staged SQL version writer

The bump tool, paper list/detail, external-review prompt and caveat list share `PAPER_VERSION_WRITE_SOURCE`. It defaults to `convex`. With `supabase`, the server calls `public.bump_working_paper_version` using its trusted, server-only `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` (service-role JWT). The other six tools and server startup still use `CONVEX_URL`. Failed SQL requests do not fall through to Convex. The RPC accepts only the service role. The caller must already be authorized to operate that local MCP. Never put its key in public client config.

For SQL, call `bigbounce_get_paper` and pass its `currentVersion.workingVersionId` as `expectedParentId`, or explicit null for an empty history. The dashboard preserves its version-string field. Detail preserves the full sorted history and imported Convex IDs; each SQL-native record uses a namespaced ID. Original Convex system creation times were not imported, so the SQL projection omits `_creationTime`. The manuscript timestamp `createdAt` is preserved. The detailed read uses one service-only MVCC snapshot and a scalar JSON response to avoid REST row caps. No caller pagination is required; very large histories still consume memory and may exceed client transport limits. Match the latest parsed datestamp, then descending created_at and ascending id. A mismatch fails closed. Re-read and review the release intent before changing a stale parent. New equal-date entries sort after their predecessor by creation time. Unsupported historical datestamps require explicit reconciliation. A successful RPC returns a JSON string with the same SQL handle format. Migrated rows retain their original convex_id; SQL-native rows leave it NULL and use database identity. A namespaced SQL handle cannot be passed to Convex APIs expecting Id<paper_versions>.

Each successful SQL call appends the row and a private request receipt in the same transaction, updating papers.site_pdf_path only if supplied. Repeat the original request unchanged after a lost response, including its original parent: the same ID returns without rewriting the pointer, even after a subsequent release. Different payloads for an existing label are rejected. Existing historical versions without receipts cannot be adopted by replay. The RPC cannot edit historical versions. Direct privileged SQL remains outside this guarantee. A pointer is working metadata. Editorial lineup downloads, manuscript files and PDF bytes have separate owners.

### Before switching writers

MCP provider selection does not fence legacy mutations. Historical tools/p*_convex_bump*.mjs scripts and other direct callers still dispatch paperVersions:bump; one-time Convex repair/seed tools and trusted SQL reconciliation/import paths can bypass the paper lock. The other six MCP tools remain on Convex, including finding audit/closure and caveat closure. SQL caveat reads can lag legacy closures until reconciled. Inventory and fence active writers, settle the remaining cross-provider and returned-ID consumers, and reconcile both histories and pointers before enabling this provider in a real client. Independent concurrent SQL writers must take the same parent lock. Verify the identity sequence will allocate above existing IDs; sequence collisions abort without changing history or pointers. Reconcile new SQL-only work before returning to legacy writes. Run the portfolio comparison in site/scripts/compare-public-paper-states.mjs after releases. This staged migration and test do not authorize a production bump.

Build with `npm install && npm run build` in this package. Run `python3 tests/bump.py` with local PostgreSQL binaries available. The test uses a disposable database and a loopback HTTP fixture with the real MCP stdio entry point.

### Staged review inputs

The two review reads are service-only. The prompt combines the working PDF pointer, the latest chronologically recorded version and its PDF metadata, focus areas, and open/deferred caveats in one database snapshot. It prepares text without sending it or reading PDF bytes. The standalone caveat list includes closed items and retains imported IDs and source ordering; SQL-native caveats use sql-paper-caveat:<id>. Original Convex system creation times are unavailable. The existing label-based closure tool still writes to Convex and cannot close a SQL-only caveat.

Legacy prompt selection sorts mixed date strings lexically. In the 12-paper acceptance sample that selected older versions for 8 papers, including P1B v2B.0.18 instead of the working v2B.0.25. The staged prompt uses the working history order used by paper detail. The catalogue edition and pinned download remain independent. All 10 imported caveat records matched available source fields. Using each legacy version's metadata reproduced all 12 reference prompt strings exactly.

### Isolated review mutation rehearsal

The SQL in `staged/review-operations.sql` is a candidate for an isolated database, outside automatic production migrations. No hosted review mutation authority was installed. `REVIEW_OPERATION_SOURCE` defaults to `convex`. To exercise the staged path requires both provider switches set to `supabase`, the public gateway key in `SUPABASE_ANON_KEY`, and a separately authenticated `REVIEW_OPERATOR_JWT`. The function checks the gateway-verified JWT subject against a private, initially empty capability table. Read, truth audit, finding closure and caveat closure have distinct grants. No service-role credential is sent on this path; never grant arbitrary clients direct database sessions with permission to impersonate gateway JWT claims. Existing privileged database administrators remain trusted.

First read the row's opaque revision. Global open findings include in-progress rows; the legacy paper-scoped query returns only open rows. With the review flag enabled, pass `findingId` to the same list tool to retrieve a single row after audit or closure. Caveats are retrieved by paper. Submit `expectedRevision` with the desired mutation. An identical already-applied state is acknowledged without changing its timestamp. A differing stale request fails. Finding closure requires an in-progress audited row; a historical closed finding cannot be reopened through the staged audit. Caveat closures retain the original method, artifact, commit and note and reject contradictory retries. The legacy numeric creation time is absent from the imported SQL records; the CAS revision is additional.

For rollback before any SQL write, remove the review override; remove the paper provider override as well to restore Convex review reads and writes together. After any real SQL write, fence the direct Convex and SQL writers, reconcile revision evidence, IDs and closure timestamps, and confirm readback before changing provider. Production adoption requires an explicit mapping from existing authenticated subjects to the individual authorized review capabilities and a source fence. No identities or grants are populated by the staged SQL.
