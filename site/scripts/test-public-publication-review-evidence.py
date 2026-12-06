"""Rehearse anonymous review evidence through the SQL gateway and static page."""
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError

SITE = Path(__file__).resolve().parents[1]
MIGRATIONS = SITE.parent / "supabase/migrations"
RPC = "public_publication_review_evidence"
SLUGS = ["paper-a3m", "paper-1n", "paper-4p", "paper-af", "paper-2", "paper-su", "paper-1b"]
TARGET = {slug: "v1.2.3" for slug in SLUGS}

def port():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]

def run():
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as temporary:
        root = Path(temporary)
        db_port, rest_port = port(), port()
        env = dict(os.environ, PGHOST="127.0.0.1", PGPORT=str(db_port),
                   PGUSER="postgres", PGDATABASE="postgres")
        psql = ["psql", "-XqAt", "-v", "ON_ERROR_STOP=1"]

        def query(sql):
            return subprocess.check_output(psql + ["-c", sql], env=env, text=True).strip()

        subprocess.run(["initdb", "-A", "trust", "-U", "postgres", "-D", root / "db"],
                       check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["pg_ctl", "-D", root / "db", "-l", root / "pg.log", "-o",
                        f"-h 127.0.0.1 -c unix_socket_directories= -p {db_port}", "-w", "start"],
                       check=True, stdout=subprocess.DEVNULL)
        gateway = None
        try:
            query("create role anon; create role authenticated; create role service_role;")
            migration, = MIGRATIONS.glob(f"*{RPC}.sql")
            for source in [MIGRATIONS / "20261130000000_init.sql",
                           MIGRATIONS / "20261204210000_public_portfolio_snapshot.sql", migration]:
                subprocess.run(psql + ["-f", source], env=env, check=True, stdout=subprocess.DEVNULL)
            signature = RPC + "(jsonb)"
            for role, allowed in [("anon", "t"), ("authenticated", "f"), ("service_role", "f")]:
                assert query(f"select has_function_privilege('{role}', '{signature}', 'execute')") == allowed
            assert query(f"select prosecdef from pg_proc where oid='{signature}'::regprocedure") == "f"

            values = ", ".join(f"('{slug}','{i}')" for i, slug in enumerate(SLUGS))
            query(f"""
                insert into papers(slug,number,title,short_title,target_journal,status,tex_path,site_pdf_path,focus_areas)
                select slug,num,slug,slug,'PRD','in-revision','fixture.tex','/papers/fixture.pdf','[]' from (values {values}) v(slug,num);
                insert into paper_versions
                    (paper_slug,version,datestamp,tex_commit,pdf_md5,pdf_pages,pdf_size_bytes,changelog,created_at)
                select slug,'v1.2.3','2026-12-01','test','test',1,100,'fixture',1796083200000 from papers;
                insert into paper_versions
                    (paper_slug,version,datestamp,tex_commit,pdf_md5,pdf_pages,pdf_size_bytes,changelog,created_at)
                values ('paper-a3m','v1.2.2','2026-11-30','test','test',1,100,'fixture',1795996800000);
                insert into papers_external_reviews
                    (paper_slug,source,reviewer_label,received_at,blocker_count,major_count,minor_count,
                     recommendation,paper_version_reviewed,notes)
                select 'paper-a3m', source, 'private-label','2026-12-02',0,0,0,'pending',version,'private-notes'
                from (values ('internal-stage3','v1.2.3'),('internal-stage3','v1.2.2'),
                     ('internal-stage3',null),('internal-stage3','   '),
                     ('colleague-private','v1.2.3'),('houston-paste','v1.2.3')) v(source,version);
            """)
            acl, = MIGRATIONS.glob("*limit_public_review_columns.sql")
            subprocess.run(psql + ["-f", acl], env=env, check=True)
            for role in ("anon", "authenticated"):
                assert query(f"select has_table_privilege('{role}', 'papers_external_reviews', 'select')") == "f"
                assert query(f"select has_table_privilege('{role}', 'papers_external_reviews', 'truncate')") == "f"
                for field in ("notes", "pdf_url", "convex_id", "r_round_id"):
                    assert query(f"select has_column_privilege('{role}', 'papers_external_reviews', '{field}', 'select')") == "f"
                assert query(f"set role {role}; select count(id) from papers_external_reviews where source <> 'internal-stage3'") == "0"
            assert query("set role service_role; select count(notes) from papers_external_reviews") == "6"
            connection = dict(env, PGRST_DB_URI=f"postgres://postgres@127.0.0.1:{db_port}/postgres",
                              PGRST_DB_ANON_ROLE="anon", PGRST_DB_SCHEMAS="public",
                              PGRST_SERVER_HOST="127.0.0.1", PGRST_SERVER_PORT=str(rest_port),
                              PGRST_DB_MAX_ROWS="1")
            endpoint = f"http://127.0.0.1:{rest_port}"

            def fetch(versions):
                req = Request(endpoint + "/rpc/" + RPC, json.dumps({"p_versions": versions}).encode(),
                              headers={"Content-Type": "application/json"})
                with urlopen(req, timeout=4) as response:
                    body = response.read()
                assert b"private-" not in body
                return json.loads(body)

            with (root / "rest.log").open("w") as log:
                gateway = subprocess.Popen([os.environ["POSTGREST"]], env=connection,
                                           stdout=log, stderr=subprocess.STDOUT)
                for _ in range(80):
                    try:
                        result = fetch(TARGET)
                        break
                    except OSError:
                        if gateway.poll() is not None:
                            raise RuntimeError((root / "rest.log").read_text())
                        time.sleep(.05)
                else:
                    raise RuntimeError((root / "rest.log").read_text())
            fields = "reviewer_label,received_at,recommendation,major_count,minor_count,paper_version_reviewed"
            relative = "/papers_external_reviews?paper_slug=eq.paper-a3m&order=received_at.desc&limit=12"
            with urlopen(endpoint + relative + "&source=eq.internal-stage3&select=" + fields, timeout=4) as response:
                rows = json.load(response)
            assert rows and set(rows[0]) == set(fields.split(","))
            with urlopen(endpoint + relative + "&source=eq.colleague-private&select=" + fields, timeout=4) as response:
                assert json.load(response) == []
            for suffix in ("", "&select=notes", "&select=pdf_url", "&select=source&notes=not.is.null"):
                try:
                    urlopen(endpoint + relative + suffix, timeout=4).close()
                except HTTPError as error:
                    assert error.code in (401, 403) and json.load(error)["code"] == "42501"
                else:
                    raise AssertionError("Unexpected permission for a raw review read")
            assert len(result) == len(TARGET)
            assert next(r for r in result if r["slug"] == "paper-a3m") == {
                "slug": "paper-a3m", "version": "v1.2.3", "reviewRecords": 4,
                "versionedRecords": 2, "versionMatches": 1,
            }
            assert fetch({"paper-a3m": "v1.2.2"})[0]["versionMatches"] == 1
            assert fetch({"paper-a3m": None})[0]["versionMatches"] == 0
            assert fetch({"paper-a3m": "v9.9.9"}) == []
            assert fetch({"paper-missing": "v1.2.3"}) == []
            assert fetch({f"paper-test{i}": None for i in range(41)} | TARGET) == []
            assert fetch([]) == []
            print("Anonymous gateway: public counts, explicit columns, private row and column denial, service access, and input limits passed.")
            if os.environ.get("VERIFY_PUBLICATION_EXPORT") == "1":
                app_env = dict(os.environ, DATA_SOURCE="supabase", SUPABASE_REST_URL=endpoint,
                               NEXT_PUBLIC_SUPABASE_ANON_KEY="sb_publishable_local_fixture")
                subprocess.run(["heavy-run", SITE / "node_modules/.bin/next", "build", "--webpack"],
                               cwd=SITE, env=app_env, check=True)
                html = (SITE / "out/reviews.html").read_text()
                assert "1 match the recorded version" in html and "Coverage unknown" in html
                assert "Verification of the exact PDF requires a separate artifact receipt." in html
                assert "Publication review records are unavailable" not in html
                print("Static Reviews export: matching and unknown evidence reached the public table.")
        finally:
            if gateway is not None:
                gateway.terminate()
                gateway.wait(timeout=5)
            subprocess.run(["pg_ctl", "-D", root / "db", "-m", "fast", "-w", "stop"],
                           check=True, stdout=subprocess.DEVNULL)

if __name__ == "__main__":
    run()
