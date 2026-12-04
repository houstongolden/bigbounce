"""Disposable PostgreSQL and built MCP stdio acceptance. Run from the MCP package."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,os,subprocess,tempfile
pkg=Path(__file__).resolve().parents[1]
migrations=pkg.parents[1]/'supabase/migrations'
with tempfile.TemporaryDirectory(dir=pkg) as tmp:
    root=Path(tmp)
    env=dict(os.environ,PGHOST=tmp,PGPORT="54867",PGUSER="postgres",PGDATABASE="postgres")
    def run(sql,ok=True):
        r=subprocess.run(['psql','-XqAt','-v','ON_ERROR_STOP=1','-c',sql],env=env,capture_output=True,text=True)
        if ok: assert r.returncode==0,r.stderr
        else: assert r.returncode,r.stdout
        return r.stdout.strip() if ok else r.stderr
    subprocess.run(['initdb','-A','trust','-U','postgres','-D',root/'db'],check=True,stdout=subprocess.DEVNULL)
    subprocess.run(['pg_ctl','-D',root/'db','-l',root/'log','-o',f"-h '' -k {root} -p 54867",'-w','start'],check=True,stdout=subprocess.DEVNULL)
    try:
        for f in ['20261130000000_init.sql','20261204220000_stage_paper_version_bump.sql','20261204221000_stage_mcp_paper_reads.sql','20261204223000_stage_mcp_review_reads.sql']:
            run((migrations/f).read_text())
        run("""insert into papers(slug,number,title,short_title,target_journal,status,tex_path,site_pdf_path,focus_areas)
               values('fixture','1','Example','Ex.','other','in-revision','x','/old.pdf','[]');""")
        run("""insert into papers(convex_id,slug,number,title,short_title,target_journal,status,tex_path,site_pdf_path,focus_areas,readiness_cap)
               values('original-paper','bulk','10','Imported','Imported','other','in-revision','y','/bulk.pdf','[]',90);
               insert into paper_versions(id,convex_id,paper_slug,version,datestamp,tex_commit,pdf_md5,pdf_pages,pdf_size_bytes,changelog,created_at)
               overriding system value select 10000+i,'old-'||i,'bulk','v'||i,
               case when i=1 then 'December 2, 2026' else '2026-11-01' end,'tex','hash',1,12,'fixture',i from generate_series(1,1005)i;
               insert into r_rounds(paper_slug,paper_version_reviewed,round_label,source,vendors,dispatched_at)
               values('bulk','v1','R1','direct','[]',2);
               insert into pathc_caveats(paper_slug,label,description,status) values('bulk','c','c','deferred');""")
        for role in ['anon','authenticated']:
            for fn in ['staged_mcp_paper_states','staged_mcp_paper_caveats','staged_mcp_review_inputs']:
                assert 'permission denied' in run(f"set role {role};select {fn}('bulk')",False)
        subprocess.run(['node','tests/stdio-bump.mjs'],cwd=pkg,env=env,check=True)
        p=dict(paperSlug='fixture',version='two',datestamp='December 4, 2026',texCommit='def',pdfMd5='00'*16,pdfPages=3,pdfSizeBytes=120,changelog='next',expectedParentId='sql-paper-version:1')
        def query(p,role='service_role'):
            return f"set role {role};select public.bump_working_paper_version(convert_from(decode('{json.dumps(p).encode().hex()}','hex'),'UTF8')::jsonb)"
        for role in ['anon','authenticated']: assert 'permission denied' in run(query(p,role),False)
        def race(v):
            r=subprocess.run(['psql','-XqAt','-v','ON_ERROR_STOP=1','-c',query(dict(p,version=v))],env=env,capture_output=True,text=True)
            return r.returncode,r.stdout.strip(),r.stderr
        with ThreadPoolExecutor(2) as ex:results=list(ex.map(race,['two','other']))
        assert sorted(r[0]==0 for r in results)==[False,True] and any('Stale expected parent' in r[2] for r in results)
        assert run("select count(*)||':'||count(convex_id) from paper_versions where paper_slug='fixture'")=='2:0'
        assert run("select site_pdf_path from papers where slug='fixture'")=='/one.pdf'
        run("insert into paper_versions(paper_slug,version,datestamp,tex_commit,pdf_md5,pdf_pages,pdf_size_bytes,changelog,created_at,convex_id) values('fixture','legacy','July 1, 2026','old','x',1,1,'older',1,'legacy-provider-id')")
        assert 'Existing historical' in run(query(dict(p,version='legacy')),False)
        assert 'Backdated' in run(query(dict(p,version='old',expectedParentId='sql-paper-version:3',datestamp='2020-01-01')),False)
        run("alter table papers add constraint fixture_pointer check(site_pdf_path!='/reject.pdf')")
        run(query(dict(p,version='rollback',expectedParentId='sql-paper-version:3',sitePdfPath='/reject.pdf')),False)
        assert run("select count(*) from paper_versions where version='rollback'")=='0'
        assert run("select count(*) from paper_version_ops.bump_receipts where paper_slug='fixture'")=='2'
        winner=next(v for v,r in zip(['two','other'],results) if r[0]==0)
        third=dict(p,version='three',expectedParentId='sql-paper-version:3',sitePdfPath='/three.pdf')
        assert run(query(third)).startswith('sql-paper-version:')
        assert run(query(dict(p,version=winner)))=='sql-paper-version:3'
        assert run("select site_pdf_path from papers where slug='fixture'")=='/three.pdf'
        parent=run("select 'sql-paper-version:'||id from paper_versions where version='three'")
        run("select setval(pg_get_serial_sequence('public.paper_versions','id'),1,false)")
        assert 'duplicate key' in run(query(dict(p,version='collision',expectedParentId=parent)),False)
        assert run("select site_pdf_path from papers where slug='fixture'")=='/three.pdf'
        assert run("select paper_version_ops.stamp('2026-12-04 PDT')=timestamptz '2026-12-04 07:00 UTC'")=='t'
        run((pkg/'staged/review-operations.sql').read_text())
        run("""insert into paper_version_ops.review_operators select '00000000-0000-4000-8000-000000000001',cap from unnest(array['read','audit','close_finding','close_caveat']) cap;
          insert into paper_version_ops.review_operators values('00000000-0000-4000-8000-000000000003','read');
          insert into findings(convex_id,round_id,paper_slug,reviewer_name,finding_id,classification,location,claim,proposed_fix,closure_status)
          values('old-fixture-finding','fixture-round','fixture','fixture','F1','MAJOR','p1','claim','fix','open');""")
        for role in ['anon','service_role']:
            assert 'permission denied' in run(f"set role {role};select stage_review_operation('findings','{{}}')",False)
        subprocess.run(['node','tests/review-ops.mjs'],cwd=pkg,env=env,check=True)
        print('Passed stdio dispatch, idempotence, expected-parent race, role denials, legacy collision, identity collision, rollback and mixed dates.')
    finally: subprocess.run(['pg_ctl','-D',root/'db','-m','fast','-w','stop'],check=True,stdout=subprocess.DEVNULL)
