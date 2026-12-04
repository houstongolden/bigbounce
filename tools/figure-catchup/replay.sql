begin;
set local lock_timeout='5s';
set local statement_timeout='15s';
lock table public.paper_figures in share row exclusive mode;
create schema if not exists figure_migration;
revoke all on schema figure_migration from public;
create table if not exists figure_migration.checkpoint (
  singleton boolean primary key check(singleton), source text not null, cursor numeric not null
);
revoke all on figure_migration.checkpoint from public;
create temp table envelope on commit drop as
select convert_from(decode('__PAYLOAD_HEX__','hex'),'UTF8')::jsonb as data;
create temp view current_projection as
select coalesce(jsonb_agg(to_jsonb(f)-'id'-'inserted_at' order by convex_id collate "C"),'[]') as rows
from public.paper_figures f;
do $$
declare
  a jsonb; b jsonb; observed jsonb; prev jsonb; wanted jsonb;
  watermark figure_migration.checkpoint%rowtype;
begin
  select data->'a',data->'b' into a,b from envelope;
  select coalesce(jsonb_agg(r order by (r->>'convex_id') collate "C"),'[]') into prev
    from jsonb_array_elements(a->'rows') r;
  select coalesce(jsonb_agg(r order by (r->>'convex_id') collate "C"),'[]') into wanted
    from jsonb_array_elements(b->'rows') r;
  select rows into observed from current_projection;
  select * into watermark from figure_migration.checkpoint where singleton for update;
  if found then
    if watermark.source <> b->>'source' then raise exception 'Source mismatch'; end if;
    if watermark.cursor=(b->>'cursor')::numeric and observed=wanted then return; end if;
    if watermark.cursor<>(a->>'cursor')::numeric then raise exception 'Stale checkpoint'; end if;
  elsif a<>b then raise exception 'Bootstrap with identical captured states'; end if;
  if observed<>prev then raise exception 'Destination drift'; end if;
  -- Remove vanished identities or moved logical keys before inserts so replacements and swaps are atomic.
  delete from public.paper_figures f where not exists (
    select 1 from jsonb_populate_recordset(null::public.paper_figures,wanted) r
    where (f.convex_id,f.paper_slug,f.ordinal)=(r.convex_id,r.paper_slug,r.ordinal));
  insert into public.paper_figures as f
    (convex_id,paper_slug,ordinal,src,alt,title,"desc",paper_version,citation_label,status,added_at)
    select convex_id,paper_slug,ordinal,src,alt,title,"desc",paper_version,citation_label,status,added_at
    from jsonb_populate_recordset(null::public.paper_figures,wanted) r
    where not exists (select 1 from public.paper_figures x where x.convex_id=r.convex_id and
      to_jsonb(x)-'id'-'inserted_at'=to_jsonb(r)-'id'-'inserted_at')
    on conflict(convex_id) do update set src=excluded.src,alt=excluded.alt,title=excluded.title,
      "desc"=excluded."desc",paper_version=excluded.paper_version,citation_label=excluded.citation_label,
      status=excluded.status,added_at=excluded.added_at;
  if (select rows from current_projection)<>wanted then raise exception 'Final projection mismatch'; end if;
  insert into figure_migration.checkpoint values(true,b->>'source',(b->>'cursor')::numeric)
    on conflict(singleton) do update set cursor=excluded.cursor;
end $$;
commit;
