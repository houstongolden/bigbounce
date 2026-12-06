-- Additive publication rehearsal. Existing figure rows remain in place.
begin;
create unique index if not exists paper_figures_paper_ordinal_uidx
  on public.paper_figures (paper_slug, ordinal);

create table if not exists public.paper_figure_pool_releases (
  paper_slug text not null check (paper_slug ~ '^paper-[a-z0-9]+$'),
  pool text not null check (pool in ('in-paper', 'candidate')),
  revision bigint not null check (revision > 0),
  rows jsonb not null check (jsonb_typeof(rows) = 'array'),
  primary key (paper_slug, pool)
);

alter table public.paper_figure_pool_releases enable row level security;
revoke all on public.paper_figure_pool_releases from public, anon, authenticated;
grant select, insert, update on public.paper_figure_pool_releases to service_role;
drop policy if exists figure_pool_service on public.paper_figure_pool_releases;
create policy figure_pool_service on public.paper_figure_pool_releases
  for all to service_role using (true) with check (true);

-- Raw public reads must respect withdrawal as well as the Next.js reader.
revoke insert, update, delete, truncate, references, trigger on public.paper_figures
  from public, anon, authenticated;
drop policy if exists public_read_paper_figures on public.paper_figures;
create policy public_read_paper_figures on public.paper_figures
  for select to anon, authenticated using (true);
drop policy if exists hide_withdrawn_paper_figures on public.paper_figures;
create policy hide_withdrawn_paper_figures on public.paper_figures as restrictive
  for select to anon, authenticated using (status is distinct from 'retracted');

create or replace function public.publish_paper_figure_pool(
  p_paper_slug text,
  p_pool text,
  p_expected_revision bigint,
  p_rows jsonb,
  p_allow_empty boolean default false
) returns bigint
language plpgsql
security invoker
set search_path = ''
as $function$
declare
  previous_revision bigint;
  previous_rows jsonb;
  normalized_rows jsonb;
  new_revision bigint;
begin
  if p_paper_slug is null or p_paper_slug !~ '^paper-[a-z0-9]+$'
    or p_pool is null or p_pool not in ('in-paper', 'candidate')
    or p_expected_revision is null or p_expected_revision < 0
    or jsonb_typeof(p_rows) is distinct from 'array' then
    raise sqlstate 'PT400' using message = 'Invalid figure publication request';
  end if;
  if jsonb_array_length(p_rows) > 500 or
    (jsonb_array_length(p_rows) = 0 and p_allow_empty is distinct from true) then
    raise sqlstate 'PT400' using message = 'Figure pool is empty or exceeds its limit';
  end if;
  if exists (
    select from jsonb_array_elements(p_rows) as candidate(row)
    where jsonb_typeof(row) is distinct from 'object'
      or jsonb_typeof(row->'ordinal') is distinct from 'number'
      or (row->>'ordinal') !~ '^[1-9][0-9]{0,5}$'
      or jsonb_typeof(row->'src') is distinct from 'string'
      or (row->>'src') !~ '^/images/[^?#[:cntrl:]]+$'
      or (row->>'src') ~* '(^|/)\.\.?(/|$)|%(2e|2f|5c)'
      or strpos(row->>'src', chr(92)) > 0
      or jsonb_typeof(row->'title') is distinct from 'string'
      or jsonb_typeof(row->'alt') is distinct from 'string'
      or jsonb_typeof(row->'desc') is distinct from 'string'
      or jsonb_typeof(row->'paper_version') is distinct from 'string'
      or btrim(row->>'paper_version') = ''
      or coalesce(jsonb_typeof(row->'citation_label'), 'null') not in ('string', 'null')
      or row - array['ordinal','src','title','alt','desc','paper_version','citation_label'] <> '{}'::jsonb
  ) or (
    select count(distinct row->>'ordinal') from jsonb_array_elements(p_rows) as candidate(row)
  ) <> jsonb_array_length(p_rows) then
    raise sqlstate 'PT400' using message = 'Invalid or duplicate figure row';
  end if;

  select coalesce(jsonb_agg(
    jsonb_build_object('ordinal', f.ordinal, 'src', f.src, 'title', f.title, 'alt', f.alt,
      'desc', f."desc", 'paper_version', f.paper_version, 'citation_label', f.citation_label)
    order by f.ordinal), '[]'::jsonb)
  into normalized_rows
  from jsonb_to_recordset(p_rows) as f(ordinal integer, src text, title text, alt text,
    "desc" text, paper_version text, citation_label text);

  -- Serialize both pools for a paper because the gallery identity is paper/ordinal.
  perform pg_advisory_xact_lock(hashtextextended('bigbounce.figures:' || p_paper_slug, 0));
  select revision, rows into previous_revision, previous_rows
  from public.paper_figure_pool_releases where paper_slug = p_paper_slug and pool = p_pool;
  previous_revision := coalesce(previous_revision, 0);
  if normalized_rows = previous_rows and p_expected_revision in (previous_revision, previous_revision - 1) then
    return previous_revision;
  end if;
  if p_expected_revision <> previous_revision then
    raise sqlstate 'PT409' using message = 'Figure pool revision changed';
  end if;

  if exists (
    select from public.paper_figures as existing
    join jsonb_to_recordset(normalized_rows) as incoming(ordinal integer) using (ordinal)
    where existing.paper_slug = p_paper_slug and existing.status is distinct from 'retracted'
      and coalesce(existing.status, 'in-paper') <> p_pool
  ) then
    raise sqlstate 'PT409' using message = 'A figure ordinal is already used by the other pool';
  end if;

  insert into public.paper_figures (paper_slug, ordinal, src, alt, title, "desc", paper_version, citation_label, status, added_at)
  select p_paper_slug, f.ordinal, f.src, f.alt, f.title, f."desc", f.paper_version,
    f.citation_label, p_pool, extract(epoch from statement_timestamp()) * 1000
  from jsonb_to_recordset(normalized_rows) as f(ordinal integer, src text, title text, alt text,
    "desc" text, paper_version text, citation_label text)
  on conflict (paper_slug, ordinal) do update set
    src = excluded.src, alt = excluded.alt, title = excluded.title, "desc" = excluded."desc",
    paper_version = excluded.paper_version, citation_label = excluded.citation_label, status = excluded.status;

  update public.paper_figures as existing set status = 'retracted'
  where existing.paper_slug = p_paper_slug and coalesce(existing.status, 'in-paper') = p_pool
    and not exists (select from jsonb_to_recordset(normalized_rows) as f(ordinal integer)
      where f.ordinal = existing.ordinal);

  new_revision := previous_revision + 1;
  insert into public.paper_figure_pool_releases (paper_slug, pool, revision, rows)
  values (p_paper_slug, p_pool, new_revision, normalized_rows)
  on conflict (paper_slug, pool) do update set revision = excluded.revision, rows = excluded.rows;
  return new_revision;
end;
$function$;

revoke all on function public.publish_paper_figure_pool(text, text, bigint, jsonb, boolean)
  from public, anon, authenticated;
grant execute on function public.publish_paper_figure_pool(text, text, bigint, jsonb, boolean)
  to service_role;

commit;
