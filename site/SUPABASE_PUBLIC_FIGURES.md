# BigBounce public figure source

The portfolio figure gallery, Explore count, and paper galleries can use the hosted `public.paper_figures` table through the anonymous REST API. The reader selects only the display fields, checks the exact response count, and filters retractions. The December 5 parity rehearsal matched all 63 figures across five papers between two stable Convex reads, the hosted anonymous Supabase API, and the published gallery. The direct backend comparison includes paper version, citation label, status, ordinal, asset path, title, alt text, and caption.

For a preview, set `BIGBOUNCE_FIGURES_SOURCE=supabase` and provide the approved project origin and publishable key using the two server variables in `.env.example`. In Supabase mode the Next.js pages skip the old Convex figure fetch and the build skips refreshing the Convex-backed bundled snapshot. Empty results display no figures. Failed or partial reads display an unavailable state. Other paper, activity, review, readiness, and publication reads use their existing sources.

Run the reader regression with `node --experimental-strip-types --test scripts/test-supabase-figures.test.mjs`. Verify the preview gallery order, source versions, citation labels, paper galleries, and asset paths against the published site. Follow the paper-figure publication workflow and confirm retractions are applied to the selected source before switching production or reverting the source.

## Publication and withdrawal

The hosted figures audited on December 5 all shared the same December 2 ingestion timestamp. The publication rehearsal adds `publish_paper_figure_pool` in `site/scripts/sql/publish-paper-figure-pool.sql`. Review and apply that additive SQL in the intended database before enabling the Supabase publisher. Its service-role-only function replaces one paper’s `in-paper` or `candidate` pool in a single transaction. Each request supplies the expected pool revision. A matching retry returns the existing revision. A stale revision or an ordinal owned by the other pool returns HTTP 409.

With `BIGBOUNCE_FIGURES_SOURCE=supabase`, run the relevant seeder with `--paper` and `--expected-revision`. Supply the approved Supabase origin and `BIGBOUNCE_FIGURES_SUPABASE_PUBLISHER_KEY` only in the publisher’s environment. Revision zero is the starting point for a pool with no publication record. The seeders collect the complete pool before sending and fail on missing assets. Verify the assets on the target site before publishing a release.

```sh
BIGBOUNCE_FIGURES_SOURCE=supabase node tools/seed_paper_figures.mjs --paper paper-3 --expected-revision 0
BIGBOUNCE_FIGURES_SOURCE=supabase node tools/seed_paper_figure_candidates.mjs --paper paper-3 --expected-revision 0
```

To withdraw individual figures, publish the approved source with those figures removed. The RPC leaves private tombstones and hides them from both anonymous and signed-in public reads, including direct Data API requests. The RPC accepts a deliberately empty pool only when the operator explicitly sets `p_allow_empty` in a reviewed publication. On a stale revision read back the current release and reconcile the intended contents before retrying. Never blindly advance a stale writer’s expected revision.

Use a fresh local Postgres database for `psql -X -f site/scripts/sql/test-paper-figure-pool.sql` and run `node --test site/scripts/test-figure-publisher.test.mjs`. The SQL fixture checks exact retries, conflicting ordinals, superseded figures, permission boundaries and the restrictive withdrawal policy. The [transport receipt](scripts/sql/figure-publisher-transport-receipt.json) records a separate real PostgREST 16.6 rehearsal over loopback HTTPS. Both seed commands published and retried. Anonymous and signed-in readers were denied publication, the old revision returned HTTP 409 after withdrawal, and the existing gallery reader returned only the surviving candidate. Hosted staging still needs its own transport round trip. Verify one addition and one withdrawal through the same pipeline that will be used in production. Reconcile withdrawals against the legacy source before a rollback can reopen it. The production reader switch remains a separate action.
