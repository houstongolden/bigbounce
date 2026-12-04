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

set local lock_timeout='2s'; set local statement_timeout='15s';
create function pg_temp.require(ok boolean, msg text) returns void language plpgsql as $$begin
if ok is distinct from true then raise exception 'check failed %',msg; end if;end$$;
create function pg_temp.denied(stmt text,code text,msg text default null) returns void language plpgsql as $$begin
begin execute stmt; exception when others then
 if sqlstate=code and (msg is null or sqlerrm=msg) then return; end if;raise;end;
raise exception 'expected denial';end$$;
insert into public.findings(id,round_id,paper_slug,reviewer_name,finding_id,classification,location,claim,proposed_fix,closure_status)
overriding system value values(-290001,'synthetic','ops29-rollback','synthetic','x','MINOR','test','test','test','open');
insert into public.pathc_caveats(id,paper_slug,label,description,status) overriding system value values(-290001,'ops29-rollback','synthetic','test','open');

insert into paper_version_ops.review_operators values ('c49ef611-8c9c-42bf-8cc0-c04d63244ff6','read');
insert into paper_version_ops.review_operators values ('7e7ea7f8-f90b-4fd3-a3f2-fecc18cb7221','audit');
insert into paper_version_ops.review_operators values ('610de73a-649b-4e8f-b47a-a6f8432613a7','close_finding');
insert into paper_version_ops.review_operators values ('a6abb23f-0aa0-4e66-b509-751310288045','close_caveat');
set local role anon; select pg_temp.denied($q$select public.stage_review_operation('findings','{}')$q$,'42501'); reset role; set local role authenticated;
select set_config('request.jwt.claims','{"sub": "c49ef611-8c9c-42bf-8cc0-c04d63244ff6", "role": "authenticated"}',true);
select pg_temp.denied($q$select public.stage_review_operation('audit','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('close_finding','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('close_caveat','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb)$q$,'42501','Review operator grant required');
select set_config('request.jwt.claims','{"sub": "7e7ea7f8-f90b-4fd3-a3f2-fecc18cb7221", "role": "authenticated"}',true);
select pg_temp.denied($q$select public.stage_review_operation('findings','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('caveats','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('close_finding','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('close_caveat','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb)$q$,'42501','Review operator grant required');
select set_config('request.jwt.claims','{"sub": "610de73a-649b-4e8f-b47a-a6f8432613a7", "role": "authenticated"}',true);
select pg_temp.denied($q$select public.stage_review_operation('findings','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('caveats','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('audit','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('close_caveat','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb)$q$,'42501','Review operator grant required');
select set_config('request.jwt.claims','{"sub": "a6abb23f-0aa0-4e66-b509-751310288045", "role": "authenticated"}',true);
select pg_temp.denied($q$select public.stage_review_operation('findings','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('caveats','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('audit','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('close_finding','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)$q$,'42501','Review operator grant required');
select set_config('request.jwt.claims','{"sub": "da902742-2045-4259-bde6-3de5843df763", "role": "authenticated"}',true);
select pg_temp.denied($q$select public.stage_review_operation('findings','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('caveats','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('audit','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('close_finding','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)$q$,'42501','Review operator grant required');
select pg_temp.denied($q$select public.stage_review_operation('close_caveat','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb)$q$,'42501','Review operator grant required');
select set_config('request.jwt.claims','{"sub": "da902742-2045-4259-bde6-3de5843df763", "role": "authenticated"}',true);
do $$declare n int;begin
begin update public.findings set claim='forbidden' where id=-290001;get diagnostics n=row_count;
if n<>0 then raise exception 'unexpected direct update'; end if;
exception when insufficient_privilege then null;end;
begin update public.pathc_caveats set description='forbidden' where id=-290001;get diagnostics n=row_count;
if n<>0 then raise exception 'unexpected direct caveat update'; end if;
exception when insufficient_privilege then null;end;
end$$;
select set_config('request.jwt.claims','{"sub": "c49ef611-8c9c-42bf-8cc0-c04d63244ff6", "role": "authenticated"}',true);
select pg_temp.require(jsonb_array_length(public.stage_review_operation('findings','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb))=1 and (public.stage_review_operation('findings','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)->0) @> '{"closureStatus": "open"}'::jsonb,'f0 readback');
select set_config('ops29.f0',public.stage_review_operation('findings','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)->0->>'revision',true);
select set_config('request.jwt.claims','{"sub": "c49ef611-8c9c-42bf-8cc0-c04d63244ff6", "role": "authenticated"}',true);
select pg_temp.require(jsonb_array_length(public.stage_review_operation('caveats','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb))=1 and (public.stage_review_operation('caveats','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb)->0) @> '{"status": "open"}'::jsonb,'c0 readback');
select set_config('ops29.c0',public.stage_review_operation('caveats','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb)->0->>'revision',true);
select set_config('request.jwt.claims','{"sub": "7e7ea7f8-f90b-4fd3-a3f2-fecc18cb7221", "role": "authenticated"}',true);
select pg_temp.require(public.stage_review_operation('audit','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb|| jsonb_build_object('expectedRevision',current_setting('ops29.f0')) || '{"verdict": "VERIFIED", "evidence": "synthetic"}'::jsonb)='null'::jsonb,'successful operation or identical replay');
select pg_temp.require(public.stage_review_operation('audit','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb|| jsonb_build_object('expectedRevision',current_setting('ops29.f0')) || '{"verdict": "VERIFIED", "evidence": "synthetic"}'::jsonb)='null'::jsonb,'successful operation or identical replay');
select set_config('request.jwt.claims','{"sub": "c49ef611-8c9c-42bf-8cc0-c04d63244ff6", "role": "authenticated"}',true);
select pg_temp.require(jsonb_array_length(public.stage_review_operation('findings','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb))=1 and (public.stage_review_operation('findings','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)->0) @> '{"truthAuditVerdict": "VERIFIED", "truthAuditEvidence": "synthetic", "closureStatus": "in-progress"}'::jsonb,'f1 readback');
select set_config('ops29.f1',public.stage_review_operation('findings','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)->0->>'revision',true);
select set_config('request.jwt.claims','{"sub": "7e7ea7f8-f90b-4fd3-a3f2-fecc18cb7221", "role": "authenticated"}',true);
select pg_temp.denied($q$select public.stage_review_operation('audit','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb|| jsonb_build_object('expectedRevision',current_setting('ops29.f0')) || '{"verdict": "VERIFIED", "evidence": "changed"}'::jsonb)$q$,'P0001','Stale or closed finding');
select set_config('request.jwt.claims','{"sub": "610de73a-649b-4e8f-b47a-a6f8432613a7", "role": "authenticated"}',true);
select pg_temp.denied($q$select public.stage_review_operation('close_finding','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb|| jsonb_build_object('expectedRevision',current_setting('ops29.f0')) || '{"closureStatus": "closed-by-real-action", "closureNote": "synthetic"}'::jsonb)$q$,'P0001','Stale or unaudited finding');
select set_config('request.jwt.claims','{"sub": "610de73a-649b-4e8f-b47a-a6f8432613a7", "role": "authenticated"}',true);
select pg_temp.require(public.stage_review_operation('close_finding','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb|| jsonb_build_object('expectedRevision',current_setting('ops29.f1')) || '{"closureStatus": "closed-by-real-action", "closureNote": "synthetic"}'::jsonb)='null'::jsonb,'successful operation or identical replay');
select pg_temp.require(public.stage_review_operation('close_finding','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb|| jsonb_build_object('expectedRevision',current_setting('ops29.f1')) || '{"closureStatus": "closed-by-real-action", "closureNote": "synthetic"}'::jsonb)='null'::jsonb,'successful operation or identical replay');
select set_config('request.jwt.claims','{"sub": "c49ef611-8c9c-42bf-8cc0-c04d63244ff6", "role": "authenticated"}',true);
select pg_temp.require(jsonb_array_length(public.stage_review_operation('findings','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb))=1 and (public.stage_review_operation('findings','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)->0) @> '{"closureStatus": "closed-by-real-action", "closureNote": "synthetic"}'::jsonb,'f2 readback');
select set_config('ops29.f2',public.stage_review_operation('findings','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb)->0->>'revision',true);
select set_config('request.jwt.claims','{"sub": "610de73a-649b-4e8f-b47a-a6f8432613a7", "role": "authenticated"}',true);
select pg_temp.denied($q$select public.stage_review_operation('close_finding','{"paperSlug": "ops29-rollback", "findingId": "sql-finding:-290001"}'::jsonb|| jsonb_build_object('expectedRevision',current_setting('ops29.f1')) || '{"closureStatus": "closed-by-real-action", "closureNote": "changed"}'::jsonb)$q$,'P0001','Stale or unaudited finding');
select set_config('request.jwt.claims','{"sub": "a6abb23f-0aa0-4e66-b509-751310288045", "role": "authenticated"}',true);
select pg_temp.require(public.stage_review_operation('close_caveat','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb|| jsonb_build_object('expectedRevision',current_setting('ops29.c0')) || '{"closureMethod": "real-computation", "closureNote": "synthetic"}'::jsonb)='null'::jsonb,'successful operation or identical replay');
select pg_temp.require(public.stage_review_operation('close_caveat','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb|| jsonb_build_object('expectedRevision',current_setting('ops29.c0')) || '{"closureMethod": "real-computation", "closureNote": "synthetic"}'::jsonb)='null'::jsonb,'successful operation or identical replay');
select set_config('request.jwt.claims','{"sub": "c49ef611-8c9c-42bf-8cc0-c04d63244ff6", "role": "authenticated"}',true);
select pg_temp.require(jsonb_array_length(public.stage_review_operation('caveats','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb))=1 and (public.stage_review_operation('caveats','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb)->0) @> '{"status": "closed", "closureMethod": "real-computation", "closureNote": "synthetic"}'::jsonb,'c1 readback');
select set_config('ops29.c1',public.stage_review_operation('caveats','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb)->0->>'revision',true);
select set_config('request.jwt.claims','{"sub": "a6abb23f-0aa0-4e66-b509-751310288045", "role": "authenticated"}',true);
select pg_temp.denied($q$select public.stage_review_operation('close_caveat','{"paperSlug": "ops29-rollback", "label": "synthetic"}'::jsonb|| jsonb_build_object('expectedRevision',current_setting('ops29.c0')) || '{"closureMethod": "real-computation", "closureNote": "changed"}'::jsonb)$q$,'P0001','Stale or closed caveat');
reset role; rollback;
select to_regprocedure('public.stage_review_operation(text,jsonb)') is null as function_absent,
to_regclass('paper_version_ops.review_operators') is null as grants_absent,
(select count(*) from public.findings where id=-290001) as synthetic_findings,
(select count(*) from public.pathc_caveats where id=-290001) as synthetic_caveats,
(select count(*) from public.findings) findings,(select count(*) from public.pathc_caveats) caveats;