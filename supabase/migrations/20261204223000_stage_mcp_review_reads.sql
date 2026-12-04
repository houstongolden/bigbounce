-- These RPCs use the same role and transaction snapshot as the staged paper reads.
create function public.staged_mcp_paper_caveats(p_slug text)
returns jsonb language sql stable security invoker set search_path='' as $$
  select coalesce(jsonb_agg(jsonb_strip_nulls(jsonb_build_object(
    '_id', coalesce(c.convex_id, 'sql-paper-caveat:' || c.id),
    'paperSlug', c.paper_slug, 'label', c.label, 'description', c.description,
    'status', c.status, 'closureMethod', c.closure_method,
    'closureArtifact', c.closure_artifact, 'closureCommit', c.closure_commit,
    'closureNote', c.closure_note, 'closedAt', c.closed_at
  )) order by c.id), '[]') from public.pathc_caveats c where c.paper_slug=p_slug
$$;

create function public.staged_mcp_review_inputs(p_slug text)
returns jsonb language sql stable security invoker set search_path='' as $$
  select (select jsonb_build_object(
    'slug',p.slug,'number',p.number,'title',p.title,'targetJournal',p.target_journal,
    'texPath',p.tex_path,'pdfPath',p.site_pdf_path,'focusAreas',p.focus_areas,
    'currentVersion',(select jsonb_build_object('version',v.version,'pdfPages',v.pdf_pages,
      'pdfSizeBytes',v.pdf_size_bytes,'pdfMd5',v.pdf_md5) from public.paper_versions v
      where v.paper_slug=p.slug order by paper_version_ops.stamp(v.datestamp) desc,
      v.created_at desc,v.id limit 1),
    'caveats', public.staged_mcp_paper_caveats(p.slug)
  ) from public.papers p where p.slug=p_slug)
$$;

revoke all on function public.staged_mcp_paper_caveats(text),public.staged_mcp_review_inputs(text)
  from public,anon,authenticated,service_role;
grant execute on function public.staged_mcp_paper_caveats(text),public.staged_mcp_review_inputs(text) to service_role;
