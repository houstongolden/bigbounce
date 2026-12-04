-- Run with psql -v ON_ERROR_STOP=1 after installing the migration in a disposable DB.
begin;
do $$
declare
  slug text := 'test-'||gen_random_uuid();
  k text;
  n integer;
  rows jsonb;
  receipt jsonb;
  applied jsonb;
  again jsonb;
  original_id text;
begin
  if has_function_privilege('anon','public.sync_figure_batch(text,text,jsonb,integer[],text)','EXECUTE')
     or has_function_privilege('authenticated','public.sync_figure_batch(text,text,jsonb,integer[],text)','EXECUTE')
     or not has_function_privilege('service_role','public.sync_figure_batch(text,text,jsonb,integer[],text)','EXECUTE')
     then raise exception 'Incorrect RPC grants'; end if;
  foreach k in array array['in-paper','candidate'] loop
    n := case k when 'in-paper' then 1 else 101 end;
    insert into public.paper_figures(convex_id,paper_slug,ordinal,src,alt,title,"desc",paper_version,status,added_at)
      values (slug||n,slug,n,'/old','alt','old','old','v1',k,1);
    rows := jsonb_build_array(jsonb_build_object('ordinal',n,'paperSlug',slug,'status',k,'src','/new',
      'alt','alt','title','new','desc','new','paperVersion','v2'));
    receipt := public.sync_figure_batch(slug,k,rows);
    applied := public.sync_figure_batch(slug,k,rows,'{}',receipt->>'expected');
    again := public.sync_figure_batch(slug,k,rows,'{}',receipt->>'expected');
    if applied->>'edited'<>'1' or again->>'mode'<>'retry' or again->>'result'<>applied->>'result' then
      raise exception 'Retry failed'; end if;
    select convex_id into original_id from public.paper_figures where paper_slug=slug and ordinal=n;
    if original_id<>slug||n then raise exception 'Legacy ID changed'; end if;

    -- An earlier successful request must not overwrite an intervening change.
    update public.paper_figures set title='intervening' where paper_slug=slug and ordinal=n;
    begin
      perform public.sync_figure_batch(slug,k,rows,'{}',receipt->>'expected');
      raise exception 'Unexpected stale replay' using errcode='XX000';
    exception when raise_exception then null; end;

    receipt := public.sync_figure_batch(slug,k,'[]');
    if receipt->'absent'<>to_jsonb(array[n]) then raise exception 'Missing absence'; end if;
    begin
      perform public.sync_figure_batch(slug,k,'[]','{}',receipt->>'expected');
      raise exception 'Unexpected success' using errcode='XX000';
    exception when raise_exception then null; end;
    if (public.sync_figure_batch(slug,k,rows)->>'expected')<>receipt->>'expected' then raise exception 'Failed write changed state'; end if;
    perform public.sync_figure_batch(slug,k,'[]',array[n],receipt->>'expected');
    begin
      perform public.sync_figure_batch(slug,k,rows);
      raise exception 'Unexpected restoration' using errcode='XX000';
    exception when raise_exception then null; end;
    if (select status from public.paper_figures where paper_slug=slug and ordinal=n)<>'retracted'
      then raise exception 'Missing tombstone'; end if;
  end loop;
end $$;
rollback;
