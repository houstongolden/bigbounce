-- Named slug returns one detailed row, NULL requests the dashboard. One MVCC
-- snapshot; scalar JSON return preserves full histories past the REST row cap.
create function public.staged_mcp_paper_states(p_slug text)
returns jsonb language sql stable security invoker set search_path='' as $$
 select coalesce(jsonb_agg(jsonb_build_object(
   'paper', jsonb_strip_nulls(jsonb_build_object(
      '_id',coalesce(p.convex_id,'sql-paper:'||p.id),'slug',p.slug,'number',p.number,
      'title',p.title,'shortTitle',p.short_title,'targetJournal',p.target_journal,
      'status',p.status,'texPath',p.tex_path,'sitePdfPath',p.site_pdf_path,'focusAreas',p.focus_areas,
      'houstonSignOff',p.houston_sign_off,'houstonSignOffNote',p.houston_sign_off_note,
      'novelty',p.novelty,'readinessCap',p.readiness_cap)),
   'versions', (select coalesce(jsonb_agg(row_data order by stamp desc,created_at desc,id),'[]') from (
      select jsonb_strip_nulls(jsonb_build_object(
        '_id',coalesce(v.convex_id,'sql-paper-version:'||v.id),'workingVersionId','sql-paper-version:'||v.id,
        'paperSlug',v.paper_slug,'version',v.version,'datestamp',v.datestamp,'texCommit',v.tex_commit,
        'pdfMd5',v.pdf_md5,'pdfPages',v.pdf_pages,'pdfSizeBytes',v.pdf_size_bytes,'changelog',v.changelog,
        'arxivTarballPath',v.arxiv_tarball_path,'arxivTarballSizeBytes',v.arxiv_tarball_size_bytes,
        'createdAt',v.created_at)) row_data,paper_version_ops.stamp(v.datestamp) stamp,v.created_at,v.id
      from public.paper_versions v where v.paper_slug=p.slug order by stamp desc,v.created_at desc,v.id
      limit (case when p_slug is null then 1 end)
   ) history),
   'findings', (select jsonb_build_object('open',jsonb_build_object(
       'blockers',count(*) filter(where active and classification='BLOCKER'),
       'majors',count(*) filter(where active and classification='MAJOR'),
       'minors',count(*) filter(where active and classification='MINOR'),
       'nits',count(*) filter(where active and classification='NIT'),'total',count(*) filter(where active)),
       'closed',count(*) filter(where not active),'latestClosure',max(closed_at))
     from (select closure_status in ('open','in-progress') active,classification,closed_at from public.findings where paper_slug=p.slug) f),
   'caveats',(select jsonb_build_object('open',count(*) filter(where status in ('open','deferred')),'total',count(*))
     from public.pathc_caveats where paper_slug=p.slug),
   'rRoundCount',(select count(*) from public.r_rounds where p_slug is not null and paper_slug=p.slug),
   'lastRRound',(select jsonb_strip_nulls(jsonb_build_object('_id',coalesce(r.convex_id,'sql-r-round:'||r.id),
     'paperSlug',r.paper_slug,'paperVersionReviewed',r.paper_version_reviewed,'roundLabel',r.round_label,
     'source',r.source,'vendors',r.vendors,'dispatchedAt',r.dispatched_at,'completedAt',r.completed_at,'promptText',r.prompt_text))
     from public.r_rounds r where p_slug is not null and r.paper_slug=p.slug order by r.dispatched_at desc,r.id limit 1)
 ) order by p.id),'[]') from public.papers p where p_slug is null or p.slug=p_slug
$$;
revoke all on function public.staged_mcp_paper_states(text) from public, anon,authenticated,service_role;
grant execute on function public.staged_mcp_paper_states(text) to service_role;
