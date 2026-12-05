-- A single read-only snapshot for the public timeline. Emit only its public fields.
create function public.public_activity_snapshot(p_limit integer default 200)
returns jsonb language sql stable security invoker set search_path = '' as $$
  with
    public_papers as (
      select distinct slug from public.papers where slug ~ '^paper-[a-z0-9]+$'
    ),
    versions as (
      select v.id, v.paper_slug, v.version, v.created_at
      from public.paper_versions v join public_papers p on p.slug = v.paper_slug
    ),
    rounds as (
      select r.id, r.paper_slug, r.dispatched_at, r.completed_at
      from public.r_rounds r join public_papers p on p.slug = r.paper_slug
    ),
    findings as (
      select f.id, f.paper_slug, f.classification, f.closure_status, f.closed_at
      from public.findings f join public_papers p on p.slug = f.paper_slug
    ),
    caveats as (
      select c.id, c.paper_slug, c.closed_at
      from public.pathc_caveats c join public_papers p on p.slug = c.paper_slug
    ),
    pods as (
      select id, status, started_at, stopped_at from public.pods
    ),
    events(id, kind, "paperSlug", headline, detail, "timestamp", "colorHint") as (
      select 'version:' || id, 'version_bump', paper_slug,
        case when version ~ '^[vV]?[A-Za-z0-9]+([.][A-Za-z0-9]+){1,8}([ _-][0-9]{4}-[0-9]{2}-[0-9]{2})?$'
              and length(version) <= 60 then 'Version ' || version || ' released'
          else 'Paper version released' end,
        '', created_at, '#0369a1' from versions
      union all
      select 'round:' || id, 'r_round', paper_slug, 'Review round dispatched',
        '', dispatched_at, '#7c2d12' from rounds
      union all
      select 'round-done:' || id, 'r_round_done', paper_slug, 'Review round completed',
        '', completed_at, '#16a34a' from rounds where completed_at is not null
      union all
      select 'finding:' || id,
        case when closure_status = 'closed-by-truth-audit-falsification'
             then 'finding_audit_close' else 'finding_real_close' end,
        paper_slug, 'Review finding closed', classification, closed_at, '#16a34a'
      from findings where closed_at is not null
      union all
      select 'caveat:' || id, 'caveat_close', paper_slug, 'Paper caveat closed',
        '', closed_at, '#16a34a' from caveats where closed_at is not null
      union all
      select 'pod-start:' || id, 'pod_start', null, 'Compute run started',
        '', started_at, '#0369a1' from pods
      union all
      select 'pod-stop:' || id, 'pod_stop', null, 'Compute run stopped',
        '', stopped_at, '#16a34a' from pods where stopped_at is not null
    ),
    recent as (
      select * from events where "timestamp" > 0 and "timestamp" < 8640000000000000
      order by "timestamp" desc, id asc
      limit least(300, greatest(0, coalesce(p_limit, 200)))
    )
  select jsonb_build_object(
    'events', coalesce((select jsonb_agg(to_jsonb(e) order by e."timestamp" desc, e.id asc) from recent e), '[]'),
    'summary', jsonb_build_object(
      'paperVersions', (select count(*) from versions),
      'rRounds', (select count(*) from rounds),
      'findings', (select jsonb_build_object('total', count(*),
        'open', count(*) filter (where closed_at is null), 'closed', count(*) filter (where closed_at is not null)) from findings),
      'caveats', (select jsonb_build_object('total', count(*),
        'open', count(*) filter (where closed_at is null), 'closed', count(*) filter (where closed_at is not null)) from caveats),
      'pods', (select jsonb_build_object('total', count(*),
        'running', count(*) filter (where status = 'running')) from pods)
    )
  );
$$;

revoke all on function public.public_activity_snapshot(integer) from public, anon, authenticated, service_role;
grant execute on function public.public_activity_snapshot(integer) to anon;
