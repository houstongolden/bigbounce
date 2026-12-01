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
Creating the hosted Supabase project needs Houston's OK (not yet created). Then:
`supabase link --project-ref <ref> && supabase db push`  (or `psql "$DB_URL" -f migrations/20261130000000_init.sql`),
then run `import.mjs` with `SUPABASE_URL` + `SUPABASE_SERVICE_ROLE_KEY`.

## Env vars
- `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` — site reads
- `SUPABASE_SERVICE_ROLE_KEY` — server-side/agent writes only; never ship to the browser
- `SUPABASE_REST_URL` — override REST base (e.g. `http://127.0.0.1:3001`); otherwise `SUPABASE_URL/rest/v1`

## Not snapshotted
`galaxies`, `spectral_results` (bulk), `chat_messages`, `page_views` (private). `activity_feed`
export is capped at 5000 rows. Empty in Convex: tasks, pipeline_state, reviews, models, checklist_items, mcmc_status.
