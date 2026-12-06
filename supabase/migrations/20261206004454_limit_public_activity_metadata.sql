-- Keep the columns used by the two public invoker snapshots. Preserve the
-- existing service-role and RLS behavior for private operations.
revoke all privileges on table public.findings, public.pathc_caveats, public.pods
  from public, anon, authenticated;

grant select (id, paper_slug, classification, closure_status, closed_at)
  on table public.findings to anon, authenticated;
grant select (id, paper_slug, status, closed_at)
  on table public.pathc_caveats to anon, authenticated;
grant select (id, status, started_at, stopped_at)
  on table public.pods to anon, authenticated;
