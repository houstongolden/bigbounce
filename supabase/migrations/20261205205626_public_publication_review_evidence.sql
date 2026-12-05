-- A compact anonymous projection of imported review-version metadata.
create function public.public_publication_review_evidence(p_versions jsonb)
returns jsonb language sql stable security invoker set search_path = '' as $$
  with requested as (
    select entries.key as slug, entries.value as version
    from jsonb_each_text(
      case when jsonb_typeof(p_versions) = 'object' then p_versions else '{}'::jsonb end
    ) entries
  ), eligible as (
    select requested.slug, requested.version
    from requested
    join public.papers on papers.slug = requested.slug
    where requested.slug ~ '^paper-[a-z0-9]+$'
      and (select count(*) from requested) between 1 and 40
      and (
        requested.version is null or
        (length(requested.version) <= 80 and exists (
          select 1 from public.paper_versions v
          where v.paper_slug = requested.slug and v.version = requested.version
        ))
      )
  ), counts as (
    select e.slug, e.version,
      count(r.id) as "reviewRecords",
      count(r.id) filter (where nullif(btrim(r.paper_version_reviewed), '') is not null) as "versionedRecords",
      count(r.id) filter (where r.paper_version_reviewed = e.version) as "versionMatches"
    from eligible e
    left join public.papers_external_reviews r on r.paper_slug = e.slug and r.source = 'internal-stage3'
    group by e.slug, e.version
  )
  select coalesce(jsonb_agg(to_jsonb(c) order by c.slug), '[]'::jsonb) from counts c;
$$;
revoke all on function public.public_publication_review_evidence(jsonb) from public, anon, authenticated, service_role;
grant execute on function public.public_publication_review_evidence(jsonb) to anon;
