-- Staged only. The operator list starts empty; no identity or JWT is issued.
begin;
create table paper_version_ops.review_operators (
  subject uuid not null, capability text not null check (capability in ('read','audit','close_finding','close_caveat')),
  primary key (subject,capability)
);
revoke all on paper_version_ops.review_operators from public, anon, authenticated, service_role;
create function public.stage_review_operation(operation text, args jsonb)
returns jsonb language plpgsql security definer set search_path='' set timezone='UTC' as $$
declare
  operator_subject uuid; f public.findings%rowtype; c public.pathc_caveats%rowtype;
  target text:=args->>'findingId'; slug text:=args->>'paperSlug'; target_label text:=args->>'label';
  stamp text; expected text:=args->>'expectedRevision'; result jsonb; k text;
begin
  operator_subject:=(nullif(current_setting('request.jwt.claims',true),'')::jsonb->>'sub')::uuid;
  if not exists(select from paper_version_ops.review_operators o where o.subject=operator_subject and
    o.capability=case when operation in ('findings','caveats') then 'read' else operation end) then
    raise exception 'Review operator grant required' using errcode='42501';
  end if;
  if jsonb_typeof(args) is distinct from 'object' then raise exception 'Expected review arguments'; end if;
  if operation in ('findings','caveats') then
    if operation='findings' then
      select coalesce(jsonb_agg(jsonb_strip_nulls(jsonb_build_object(
        '_id',coalesce(t.convex_id,'sql-finding:'||t.id),'revision',md5(to_jsonb(t)::text),
        'paperSlug',t.paper_slug,'roundId',t.round_id,'findingId',t.finding_id,'reviewerName',t.reviewer_name,
        'classification',t.classification,'closureStatus',t.closure_status,'location',t.location,
        'claim',t.claim,'proposedFix',t.proposed_fix,'truthAuditVerdict',t.truth_audit_verdict,
        'truthAuditEvidence',t.truth_audit_evidence,'closureCommit',t.closure_commit,'closureArtifact',t.closure_artifact,
        'closureNote',t.closure_note,'closedAt',t.closed_at)) order by (t.closure_status='in-progress'),t.id),'[]')
        into result from public.findings t where (slug is null or t.paper_slug=slug) and
        case when target is not null then coalesce(t.convex_id,'sql-finding:'||t.id)=target
             when slug is not null then t.closure_status='open' else t.closure_status in ('open','in-progress') end;
    else
      select coalesce(jsonb_agg(item||jsonb_build_object('revision',md5(to_jsonb(t)::text)) order by t.id),'[]') into result
      from jsonb_array_elements(public.staged_mcp_paper_caveats(slug)) item join public.pathc_caveats t
      on t.paper_slug=slug and coalesce(t.convex_id,'sql-paper-caveat:'||t.id)=item->>'_id';
    end if;
    return result;
  end if;
  if jsonb_typeof(args->'expectedRevision') is distinct from 'string' or expected !~ '^[0-9a-f]{32}$' then raise exception 'Expected current revision'; end if;
  if operation='audit' or operation='close_finding' then
    select * into strict f from public.findings t where coalesce(t.convex_id,'sql-finding:'||t.id)=target for update;
    stamp:=md5(to_jsonb(f)::text);
    if operation='audit' then
      if args->>'verdict' is null or args->>'verdict' not in ('VERIFIED','FALSIFIED','STALE','OUT-OF-SCOPE','OPINION')
          or jsonb_typeof(args->'evidence') is distinct from 'string' then raise exception 'Missing audit verdict/evidence'; end if;
      if f.closure_status='in-progress' and f.truth_audit_verdict=args->>'verdict' and f.truth_audit_evidence=args->>'evidence' then return 'null'; end if;
      if stamp<>expected or f.closure_status not in ('open','in-progress') then raise exception 'Stale or closed finding'; end if;
      update public.findings set truth_audit_verdict=args->>'verdict',truth_audit_evidence=args->>'evidence',closure_status='in-progress' where id=f.id;
      return 'null';
    end if;
    if args->>'closureStatus' is null or args->>'closureStatus' not in ('closed-by-real-action','closed-by-truth-audit-falsification','closed-by-artifact-verification','deferred-genuine') then raise exception 'Invalid closure status'; end if;
  elsif operation='close_caveat' then
    select * into strict c from public.pathc_caveats t where t.paper_slug=slug and t.label=target_label for update;
    stamp:=md5(to_jsonb(c)::text);
    if args->>'closureMethod' is null or args->>'closureMethod' not in ('real-computation','artifact-verification','truth-audit-falsification','text-only-no-real-action') then raise exception 'Invalid closure method'; end if;
  else raise exception 'Unknown review operation'; end if;
  foreach k in array array['closureCommit','closureArtifact','closureNote'] loop
    if args ? k and jsonb_typeof(args->k)<>'string' then raise exception 'Invalid closure field'; end if;
  end loop;
  if operation='close_finding' then
    if f.closure_status=args->>'closureStatus' and row(f.closure_commit,f.closure_artifact,f.closure_note) is not distinct from row(args->>'closureCommit',args->>'closureArtifact',args->>'closureNote') then return 'null'; end if;
    if stamp<>expected or f.truth_audit_verdict is null or f.closure_status<>'in-progress' then raise exception 'Stale or unaudited finding'; end if;
    update public.findings set closure_status=args->>'closureStatus',closure_commit=args->>'closureCommit',closure_artifact=args->>'closureArtifact',closure_note=args->>'closureNote',closed_at=floor(extract(epoch from clock_timestamp())*1000) where id=f.id;
  else
    if c.status='closed' and c.closure_method=args->>'closureMethod' and row(c.closure_commit,c.closure_artifact,c.closure_note) is not distinct from row(args->>'closureCommit',args->>'closureArtifact',args->>'closureNote') then return 'null'; end if;
    if stamp<>expected or c.status='closed' then raise exception 'Stale or closed caveat'; end if;
    update public.pathc_caveats set status='closed',closure_method=args->>'closureMethod',closure_commit=args->>'closureCommit',closure_artifact=args->>'closureArtifact',closure_note=args->>'closureNote',closed_at=floor(extract(epoch from clock_timestamp())*1000) where id=c.id;
  end if;
  return 'null';
end $$;
revoke all on function public.stage_review_operation(text,jsonb) from public,anon,authenticated,service_role;
grant execute on function public.stage_review_operation(text,jsonb) to authenticated;
commit;
