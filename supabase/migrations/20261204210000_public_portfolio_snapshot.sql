-- Serve one MVCC snapshot to the public portfolio reader. A scalar JSON
-- document is not truncated by the PostgREST limit on result-set rows.
create function public.public_portfolio_snapshot()
returns jsonb language sql stable security invoker set search_path = '' as $$
  select jsonb_build_object(
    'papers', (select coalesce(jsonb_agg(to_jsonb(p) order by p.id), '[]') from (
      select id, slug, number, short_title, status, site_pdf_path, focus_areas,
             houston_sign_off, novelty, readiness_cap from public.papers
    ) p),
    'versions', (select coalesce(jsonb_agg(to_jsonb(v) order by v.id), '[]') from (
      select id, paper_slug, version, datestamp, created_at from public.paper_versions
    ) v),
    'findings', (select coalesce(jsonb_agg(to_jsonb(f) order by f.id), '[]') from (
      select id, paper_slug, closure_status, classification from public.findings
      where closure_status in ('open','in-progress')
    ) f),
    'caveats', (select coalesce(jsonb_agg(to_jsonb(c) order by c.id), '[]') from (
      select id, paper_slug, status from public.pathc_caveats
      where status in ('open','deferred')
    ) c)
  )
$$;
revoke all on function public.public_portfolio_snapshot() from public, anon, authenticated, service_role;
grant execute on function public.public_portfolio_snapshot() to anon;
