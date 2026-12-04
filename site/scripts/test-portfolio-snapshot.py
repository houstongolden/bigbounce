"""Exercise the real migration in a disposable local Postgres database, including concurrent release."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import time

site = Path(__file__).resolve().parents[1]
migration = site.parent / "supabase/migrations/20261204210000_public_portfolio_snapshot.sql"
# A fresh database and private Unix socket; never inherit a remote database URL.
with tempfile.TemporaryDirectory(dir=Path.cwd()) as name:
    root = Path(name).resolve()
    env = dict(os.environ, PGHOST=str(root), PGPORT="54489", PGUSER="postgres", PGDATABASE="postgres")
    cmd = ["psql", "-XqAt", "-v", "ON_ERROR_STOP=1"]
    def query(sql):
        return subprocess.check_output(cmd + ["-c", sql], env=env, text=True).strip()
    subprocess.run(["initdb", "-A", "trust", "-U", "postgres", "-D", root/"db"], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["pg_ctl", "-D", root/"db", "-l", root/"log", "-o", f"-h '' -k {root} -p 54489", "-w", "start"], check=True, stdout=subprocess.DEVNULL)
    try:
        query("""
        create role anon; create role authenticated; create role service_role;
        create table papers(id int,slug text,number text,short_title text,status text,site_pdf_path text,
          focus_areas text[],houston_sign_off text,novelty text,readiness_cap int);
        create table paper_versions(id int,paper_slug text,version text,datestamp text,created_at bigint);
        create table findings(id int,paper_slug text,closure_status text,classification text);
        create table pathc_caveats(id int,paper_slug text,status text);
        grant select on all tables in schema public to anon;
        insert into papers(id,slug,short_title) values(1,'a','old');
        insert into paper_versions(id,paper_slug,version) select i,'a','old' from generate_series(1,1005)i;
        insert into findings values(1,'a','open','MAJOR');
        insert into pathc_caveats values(1,'a','open');
        """)
        query(migration.read_text())
        writer=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,env=env,text=True,bufsize=1)
        def send(sql):
            writer.stdin.write(sql+"\n"); writer.stdin.flush()
        send("begin; select pg_advisory_xact_lock(783041); select 'locked';")
        while writer.stdout.readline().strip() != "locked":
            if writer.poll() is not None: raise RuntimeError("writer stopped")
        reader=subprocess.Popen(cmd + ["-c", "set role anon; select public_portfolio_snapshot() from (select pg_advisory_xact_lock(783041)) gate"],env=dict(env,PGAPPNAME="portfolio-overlap"),stdout=subprocess.PIPE,text=True)
        for _ in range(100):
            if query("select count(*) from pg_stat_activity where application_name='portfolio-overlap' and wait_event='advisory'")=="1":break
            time.sleep(.03)
        else: raise RuntimeError("reader did not overlap the writer")
        send("update papers set short_title='new'; update paper_versions set version='new'; update findings set closure_status='closed'; update pathc_caveats set status='closed'; commit;")
        writer.communicate(timeout=10)
        before=json.loads(reader.communicate(timeout=10)[0])
        after=json.loads(query("set role anon; select public_portfolio_snapshot()"))
        for doc,label,n in [(before,"old",1),(after,"new",0)]:
            assert doc["papers"][0]["short_title"]==label
            assert len(doc["versions"])==1005 and {v["version"] for v in doc["versions"]}=={label}
            assert len(doc["findings"])==len(doc["caveats"])==n
        assert query("select has_function_privilege('authenticated','public_portfolio_snapshot()','execute')")=="f"
        print("Overlapping anonymous read saw complete old state; next read saw complete new state. All 1005 versions returned.")
    finally:
        subprocess.run(["pg_ctl","-D",root/"db","-m","fast","-w","stop"],check=True,stdout=subprocess.DEVNULL)
