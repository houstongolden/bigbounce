## Public portfolio state

The portfolio reader uses public projections of papers, paper_versions, findings and pathc_caveats with the anonymous Supabase key. One STABLE SECURITY INVOKER function reads all four tables in a single MVCC snapshot. It returns one scalar JSON object, so PostgREST row limits cannot truncate a version history. The server uses only the anon role. Empty, failed, and malformed responses use the labelled static fallback. The public comparison contacts two providers at different times; repeat after a concurrent legacy write before interpreting a difference.

Use Node 22.18+ and the site's public backend configuration to run `node scripts/compare-public-paper-states.mjs` from site/. The exit status is nonzero for any ordered-slug or DTO-field disagreement with the live legacy query. A difference requires checking both records against the approved manuscript version, date, and release PDF. A higher version alone does not establish approval. This reader writes no release data.

Public portfolio reads default to SQL. DATA_SOURCE=convex selects the legacy query and DATA_SOURCE=snapshot selects the static portfolio. Both are explicit rollback options. The paper detail version/review widget and figures have separate readers.

The status table and both research track surfaces identify recorded or snapshot manuscript versions. Reviews use only the computed readiness field from this reader. The public catalogue and the versioned download on the detail page are independently pinned by the editorial lineup. No caller selects a download from the working-state sitePdfPath.

Run `node scripts/test-sql-paper-state.mjs` for mixed-date sorting, sign-off, cap and malformed-envelope tests. With PostgreSQL binaries on PATH, `python3 scripts/test-portfolio-snapshot.py` starts a disposable local cluster and forces a release transaction to commit while the public query is waiting. It checks complete before/after states for all four tables and 1005 version rows.
