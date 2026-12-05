begin;
set local lock_timeout = '5s';
-- Content equality alone cannot distinguish an empty paper before creation from
-- the same empty paper after a later deletion. Preserve a paper-local generation
-- across that cycle. Existing outstanding approvals remain valid until a real edit.
create schema figure_batch_private;
revoke all on schema figure_batch_private from public, anon, authenticated;
grant usage on schema figure_batch_private to service_role;
create table figure_batch_private.generations (
  paper_slug text primary key,
  generation bigint not null
);
revoke all on figure_batch_private.generations from public, anon, authenticated, service_role;

create function figure_batch_private.advance(paper text) returns void
language sql set search_path = pg_catalog as $$
  insert into figure_batch_private.generations as g values (paper,1)
  on conflict (paper_slug) do update set generation=g.generation+1
$$;
revoke all on function figure_batch_private.advance(text) from public, anon, authenticated, service_role;

create function figure_batch_private.track_change() returns trigger
language plpgsql security definer set search_path = pg_catalog as $$
declare paper text;
begin
  if tg_op='TRUNCATE' then
    for paper in select distinct paper_slug from public.paper_figures order by paper_slug loop
      perform figure_batch_private.advance(paper);
    end loop;
  elsif tg_op='INSERT' then
    perform figure_batch_private.advance(new.paper_slug);
  elsif tg_op='DELETE' then
    perform figure_batch_private.advance(old.paper_slug);
  elsif new is distinct from old then
    perform figure_batch_private.advance(old.paper_slug);
    if new.paper_slug is distinct from old.paper_slug then
      perform figure_batch_private.advance(new.paper_slug);
    end if;
  end if;
  return null;
end $$;
revoke all on function figure_batch_private.track_change() from public, anon, authenticated, service_role;

create trigger figure_batch_track_change after insert or update or delete on public.paper_figures
for each row execute function figure_batch_private.track_change();
create trigger figure_batch_track_truncate before truncate on public.paper_figures
for each statement execute function figure_batch_private.track_change();

create function figure_batch_private.state_token(paper text) returns text
language sql stable security definer set search_path = pg_catalog set timezone='UTC' as $$
  with current_rows as (
    select coalesce(jsonb_agg(to_jsonb(f) order by ordinal)::text,'[]') as content
    from public.paper_figures f where paper_slug=paper
  )
  select encode(sha256(convert_to(
    case when g.generation is null then content else g.generation::text || ':' || content end,
    'UTF8')),'hex')
  from current_rows left join figure_batch_private.generations g on g.paper_slug=paper
$$;
revoke all on function figure_batch_private.state_token(text) from public, anon, authenticated;
grant execute on function figure_batch_private.state_token(text) to service_role;

create or replace function public.sync_figure_batch(
  p_paper text, p_kind text, p_rows jsonb, p_retract integer[] default '{}',
  p_expected text default null
) returns jsonb language plpgsql security invoker set search_path = pg_catalog, public set timezone = 'UTC' as $$
declare
  current_hash text;
  missing_ord integer[];
  edited integer;
  revoked integer;
  prior boolean := false;
  r record;
begin
  if nullif(btrim(p_paper),'') is null or p_kind is null or p_kind not in ('in-paper','candidate')
    or jsonb_typeof(p_rows) is distinct from 'array' or p_retract is null then
    raise exception 'Invalid figure batch scope';
  end if;
  -- Serialize plans and writes against other scopes and direct table writers.
  lock table public.paper_figures in share row exclusive mode;
  select figure_batch_private.state_token(p_paper) into current_hash;
  if exists(select 1 from jsonb_array_elements(p_rows) x group by (x->>'ordinal')::integer having count(*)>1) then
    raise exception 'Duplicate figure ordinal';
  end if;
  for r in select x, (x->>'ordinal')::integer as ordinal from jsonb_array_elements(p_rows) x loop
    if (r.x->>'paperSlug') is distinct from p_paper or (r.x->>'status') is distinct from p_kind
      or r.ordinal is null or r.ordinal < 1
      or exists(select 1 from unnest(array['src','alt','title','desc','paperVersion']) k
                where jsonb_typeof(r.x->k) is distinct from 'string')
      or exists(select 1 from public.paper_figures where paper_slug=p_paper and ordinal=r.ordinal and status is distinct from p_kind)
      then raise exception 'Invalid row, overlapping writer or attempted restoration at %',r.ordinal; end if;
  end loop;
  select coalesce(array_agg(f.ordinal::integer order by f.ordinal),'{}') into missing_ord
    from public.paper_figures f where paper_slug=p_paper and status=p_kind and not exists
    (select 1 from jsonb_array_elements(p_rows) x where (x->>'ordinal')::integer=f.ordinal);
  if p_expected is null then
    return jsonb_build_object('mode','plan','expected',current_hash,'absent',missing_ord);
  end if;
  -- A recorded exact request can be retried only while its resulting state still holds.
  select exists(select 1 from public.figure_batch_receipts where paper_slug=p_paper and kind=p_kind
    and request_hash=encode(sha256(convert_to(jsonb_build_array(p_expected,p_rows,p_retract)::text,'UTF8')),'hex')
    and result_hash=current_hash) into prior;
  if prior then return jsonb_build_object('mode','retry','result',current_hash); end if;
  if current_hash<>p_expected or missing_ord is distinct from p_retract then
    raise exception 'Stale plan or unapproved absences';
  end if;
  insert into public.paper_figures as f (convex_id,paper_slug,ordinal,src,alt,title,"desc",paper_version,citation_label,status,added_at)
    select 'pg:'||gen_random_uuid(),p_paper,(x->>'ordinal')::integer,x->>'src',x->>'alt',x->>'title',
      x->>'desc',x->>'paperVersion',x->>'citationLabel',p_kind,extract(epoch from clock_timestamp())*1000
    from jsonb_array_elements(p_rows) x
    on conflict (paper_slug,ordinal) do update set src=excluded.src,alt=excluded.alt,title=excluded.title,
      "desc"=excluded."desc",paper_version=excluded.paper_version,citation_label=excluded.citation_label
    where (f.src,f.alt,f.title,f."desc",f.paper_version,f.citation_label) is distinct from
      (excluded.src,excluded.alt,excluded.title,excluded."desc",excluded.paper_version,excluded.citation_label);
  get diagnostics edited=row_count;
  update public.paper_figures set status='retracted' where paper_slug=p_paper and status=p_kind and ordinal=any(p_retract);
  get diagnostics revoked=row_count;
  select figure_batch_private.state_token(p_paper) into current_hash;
  insert into public.figure_batch_receipts values(p_paper,p_kind,
    encode(sha256(convert_to(jsonb_build_array(p_expected,p_rows,p_retract)::text,'UTF8')),'hex'),current_hash)
    on conflict (paper_slug,kind,request_hash) do update set result_hash=excluded.result_hash;
  return jsonb_build_object('mode','applied','edited',edited,'retracted',revoked,'result',current_hash);
end $$;
commit;
