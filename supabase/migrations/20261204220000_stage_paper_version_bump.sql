-- Staged writer only. ID remains the generated bigint; convex_id remains NULL.
create schema if not exists paper_version_ops;
revoke all on schema paper_version_ops from public, anon, authenticated;
grant usage on schema paper_version_ops to service_role;
create table paper_version_ops.bump_receipts (
  paper_slug text not null, version text not null,
  version_id bigint not null unique references public.paper_versions(id),
  request jsonb not null, primary key (paper_slug,version)
);
revoke all on paper_version_ops.bump_receipts from public,anon,authenticated,service_role;
grant select,insert on paper_version_ops.bump_receipts to service_role;

-- Whitelist the observed legacy formats. Unsupported history must be reviewed
-- before accepting a child. JS interprets explicit PDT as UTC-07.
create function paper_version_ops.stamp(s text) returns timestamptz
language plpgsql stable strict set search_path = '' set timezone='UTC' set datestyle='ISO, MDY' as $$
begin
  if s ~ '^\d{4}-\d{2}-\d{2} PDT$' then
    return (left(s,10)::date + time '00:00') at time zone interval '-07:00';
  elsif s ~ '^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2}Z)?$'
     or s ~ '^(January|February|March|April|May|June|July|August|September|October|November|December) [0-9]{1,2}, [0-9]{4}$' then
    return s::timestamptz;
  end if;
  raise exception 'Unsupported version datestamp';
end $$;
revoke all on function paper_version_ops.stamp(text) from public,anon,authenticated;
grant execute on function paper_version_ops.stamp(text) to service_role;

create function public.bump_working_paper_version(request jsonb)
returns text language plpgsql volatile security invoker set search_path='' as $$
declare
  s text:=request->>'paperSlug'; v text:=request->>'version'; parent text:=request->>'expectedParentId';
  paper_id bigint; tip public.paper_versions%rowtype; receipt paper_version_ops.bump_receipts%rowtype;
  new_id bigint; stamp timestamptz; ms double precision; key text;
begin
  if jsonb_typeof(request) is distinct from 'object' or not (request ? 'expectedParentId') then
    raise exception 'SQL bump requires expectedParentId (null for empty history)';
  end if;
  foreach key in array array['paperSlug','version','datestamp','texCommit','pdfMd5','changelog'] loop
    if jsonb_typeof(request->key) is distinct from 'string' or btrim(request->>key)='' then raise exception 'Invalid %',key; end if;
  end loop;
  if request - array['paperSlug','version','datestamp','texCommit','pdfMd5','changelog','pdfPages','pdfSizeBytes','arxivTarballPath','arxivTarballSizeBytes','sitePdfPath','expectedParentId'] <> '{}'::jsonb then
    raise exception 'Unexpected bump field';
  end if;
  foreach key in array array['pdfPages','pdfSizeBytes','arxivTarballSizeBytes'] loop
    if key='arxivTarballSizeBytes' and not request ? key then continue; end if;
    if jsonb_typeof(request->key) is distinct from 'number' or (request->>key)::numeric<=0 or trunc((request->>key)::numeric)<>(request->>key)::numeric or (request->>key)::numeric>9007199254740991 then
      raise exception 'Invalid %',key;
    end if;
  end loop;
  foreach key in array array['sitePdfPath','arxivTarballPath'] loop
    if request ? key and (jsonb_typeof(request->key) is distinct from 'string' or btrim(request->>key)='') then raise exception 'Invalid %',key; end if;
  end loop;
  if parent is not null and (jsonb_typeof(request->'expectedParentId') <> 'string' or parent !~ '^sql-paper-version:[1-9][0-9]*$') then raise exception 'Invalid SQL parent handle'; end if;
  select id into strict paper_id from public.papers where slug=s for update;
  select * into receipt from paper_version_ops.bump_receipts where paper_slug=s and version=v;
  if found then
    if receipt.request<>request then raise exception 'Version already recorded with different request'; end if;
    return 'sql-paper-version:'||receipt.version_id; -- replay never rewinds PDF pointer
  end if;
  if exists(select from public.paper_versions where paper_slug=s and version=v) then
    raise exception 'Existing historical version has no matching bump receipt';
  end if;
  select * into tip from public.paper_versions where paper_slug=s
    order by paper_version_ops.stamp(datestamp) desc, created_at desc,id asc limit 1;
  if parent is distinct from ('sql-paper-version:'||tip.id) then raise exception 'Stale expected parent'; end if;
  stamp:=paper_version_ops.stamp(request->>'datestamp');
  if stamp < paper_version_ops.stamp(tip.datestamp) then raise exception 'Backdated working revision'; end if;
  ms:=floor(extract(epoch from clock_timestamp())*1000);
  if stamp=paper_version_ops.stamp(tip.datestamp) then ms:=greatest(ms,tip.created_at+1); end if;
  insert into public.paper_versions(paper_slug,version,datestamp,tex_commit,pdf_md5,pdf_pages,pdf_size_bytes,changelog,arxiv_tarball_path,arxiv_tarball_size_bytes,created_at)
  values(s,v,request->>'datestamp',request->>'texCommit',request->>'pdfMd5',(request->>'pdfPages')::float8,(request->>'pdfSizeBytes')::float8,request->>'changelog',request->>'arxivTarballPath',(request->>'arxivTarballSizeBytes')::float8,ms)
  returning id into new_id;
  if request ? 'sitePdfPath' then update public.papers set site_pdf_path=request->>'sitePdfPath' where id=paper_id; end if;
  insert into paper_version_ops.bump_receipts values(s,v,new_id,request);
  return 'sql-paper-version:'||new_id;
end $$;
revoke all on function public.bump_working_paper_version(jsonb) from public,anon,authenticated,service_role;
grant execute on function public.bump_working_paper_version(jsonb) to service_role;
