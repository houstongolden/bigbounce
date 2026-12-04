-- An operator installs this migration before opting either seeder into PostgreSQL.
create unique index paper_figures_logical_key on public.paper_figures(paper_slug, ordinal);

create function public.sync_figure_batch(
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
  select encode(sha256(convert_to(coalesce(jsonb_agg(to_jsonb(f) order by ordinal)::text,'[]'),'UTF8')),'hex')
    into current_hash from public.paper_figures f where paper_slug=p_paper;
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
  select encode(sha256(convert_to(coalesce(jsonb_agg(to_jsonb(f) order by ordinal)::text,'[]'),'UTF8')),'hex')
    into current_hash from public.paper_figures f where paper_slug=p_paper;
  insert into public.figure_batch_receipts values(p_paper,p_kind,
    encode(sha256(convert_to(jsonb_build_array(p_expected,p_rows,p_retract)::text,'UTF8')),'hex'),current_hash)
    on conflict (paper_slug,kind,request_hash) do update set result_hash=excluded.result_hash;
  return jsonb_build_object('mode','applied','edited',edited,'retracted',revoked,'result',current_hash);
end $$;

create table public.figure_batch_receipts (
  paper_slug text not null, kind text not null, request_hash text not null, result_hash text not null,
  primary key(paper_slug,kind,request_hash)
);
alter table public.figure_batch_receipts enable row level security;
revoke all on public.figure_batch_receipts from public, anon, authenticated;
grant select,insert,update on public.figure_batch_receipts to service_role;
revoke all on function public.sync_figure_batch(text,text,jsonb,integer[],text) from public, anon, authenticated;
grant execute on function public.sync_figure_batch(text,text,jsonb,integer[],text) to service_role;
