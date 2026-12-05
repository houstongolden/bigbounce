"""Run both actual seeder CLIs with disposable PostgreSQL and official PostgREST."""
import base64
import hashlib
import hmac
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[2]
def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        return sock.getsockname()[1]
def token(secret):
    encode=lambda x:base64.urlsafe_b64encode(x).rstrip(b"=")
    data=encode(b'{"alg":"HS256","typ":"JWT"}')+b'.'+encode(b'{"role":"service_role"}')
    return (data+b'.'+encode(hmac.digest(secret.encode(),data,"sha256"))).decode()

def run(work):
    db=work/"db"; pg_port=free_port(); rest_port=free_port()
    runner=os.environ.get("POSTGREST","postgrest")
    local={k:v for k,v in os.environ.items() if not k.startswith(("PG","PGRST_","SUPABASE_","FIGURE_"))}
    local.update(PGHOST=str(work),PGPORT=str(pg_port),PGUSER="postgres",PGDATABASE="postgres")
    def cmd(args,**kw):
        return subprocess.check_output(args,env=local,text=True,**kw)
    def sql(q):
        return cmd(["psql","-XqAtv","ON_ERROR_STOP=1"],input=q).strip()
    cmd(["initdb","-D",db,"--no-locale","-A","trust","-U","postgres"],stderr=subprocess.STDOUT)
    cmd(["pg_ctl","-D",db,"-l",work/"pg.log","-o",f"-k '{work}' -h '' -p {pg_port}","-w","start"])
    rest=None; proxy=None
    try:
        for path in ["20261130000000_init.sql","20261204090000_figure_batches.sql"]:
            sql((ROOT/"supabase/migrations"/path).read_text())
        sql("""create role fixture_gateway login; grant anon, service_role to fixture_gateway;
               insert into papers(slug,number,title,short_title,target_journal,status,tex_path,site_pdf_path,focus_areas)
               values('paper-2','2','test','test','other','in-revision','test','/papers/demo_v1.pdf','[]');
               insert into paper_versions(paper_slug,version,datestamp,tex_commit,pdf_md5,pdf_pages,pdf_size_bytes,changelog,created_at)
               values('paper-2','v1','2026-01-01','test','test',1,8,'test',1)""")
        secret=os.urandom(32).hex()
        rest=subprocess.Popen([runner],env={**local,"PGRST_DB_URI":f"postgresql://fixture_gateway@/postgres?host={work}&port={pg_port}",
            "PGRST_DB_ANON_ROLE":"anon","PGRST_SERVER_HOST":"127.0.0.1","PGRST_SERVER_PORT":str(rest_port),"PGRST_JWT_SECRET":secret},
            stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for _ in range(120):
            if rest.poll() is not None:raise RuntimeError("PostgREST exited")
            try:
                with socket.create_connection(("127.0.0.1",rest_port),.1):break
            except OSError:time.sleep(.1)
        else:raise RuntimeError("PostgREST unavailable")
        class Prefix(BaseHTTPRequestHandler):
            """The hosted gateway strips /rest/v1. Forward the remaining HTTP request unchanged."""
            def forward(self):
                assert self.path.startswith("/rest/v1/")
                body=self.rfile.read(int(self.headers.get("content-length",0)))
                conn=HTTPConnection("127.0.0.1",rest_port,timeout=10)
                try:
                    conn.request(self.command,self.path[len("/rest/v1"):],body=body,headers={
                        k:v for k,v in self.headers.items() if k.lower() not in {"host","connection"}})
                    resp=conn.getresponse(); data=resp.read(); self.send_response(resp.status)
                    for k,v in resp.getheaders():
                        if k.lower() not in {"content-length","transfer-encoding","connection"}:self.send_header(k,v)
                    self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)
                finally:conn.close()
            do_GET=do_POST=forward
            def log_message(self,*args):pass
        proxy=ThreadingHTTPServer(("127.0.0.1",0),Prefix)
        threading.Thread(target=proxy.serve_forever,daemon=True).start()
        fixture=work/"repo"
        def put(name,content):
            path=fixture/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(content);return path
        for script in ["seed_paper_figures","seed_paper_figure_candidates","in-paper-release","figure-batch-writer","candidate-versions"]:
            put("tools/"+script+".mjs",(ROOT/"tools"/(script+".mjs")).read_text())
        put("site/src/data/papers.ts",'export const papers=[{slug:"paper-2",version:"v1",artifacts:[{label:"Read PDF",href:"/papers/demo_v1.pdf"}]}];')
        put("public/papers/demo_v1.pdf","%PDF-fixture");put("site/public/images/demo.png","fixture")
        put("public/images/demo.png","fixture")
        date=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())
        witness=put("comparison.json",json.dumps(dict(source="papers:listAllPaperStates",observedAt=date,papers=[dict(slug="paper-2",currentVersion="v1",lastUpdated="2026-01-01",sitePdfPath="/papers/demo_v1.pdf")])))
        env={**local,"FIGURE_AUTHORITY":"supabase","SUPABASE_URL":f"http://127.0.0.1:{proxy.server_port}",
             "SUPABASE_SERVICE_ROLE_KEY":token(secret),"FIGURE_VERSION_COMPARISON":str(witness),"CONVEX_URL":"http://127.0.0.1:1"}
        def seed(kind,approval=None,fail=False,extra=None):
            name="seed_paper_figures" if kind=="in-paper" else "seed_paper_figure_candidates"
            args=["node",fixture/"tools"/(name+".mjs"),"--paper","paper-2"]
            variables=dict(env)
            if extra:variables.update(extra)
            if approval:variables["FIGURE_BATCH_APPROVAL"]=str(put("approval.json",json.dumps({kind:{"paper-2":approval}})))
            process=subprocess.run(args,env=variables,text=True,capture_output=True)
            if fail:assert process.returncode!=0;return
            if process.returncode:raise RuntimeError(process.stderr)
            return next(json.loads(line) for line in process.stdout.splitlines() if line.startswith('{"paper":'))
        def content(kind,title):
            if kind=="in-paper":
                put("research/focused_paper_source_integration/02_full_draft.tex",r"\includegraphics{demo.png}\caption{"+title+"}" if title else "% removed")
            else:
                entries=[dict(ordinal=101,src="/images/demo.png",alt="demo",title=title,desc=title)] if title else []
                put("project-context/figure-candidates.json",json.dumps({"candidates":{"paper-2":entries,"unselected":[{"src":"/missing"}]}}))
        def approve(plan):
            return dict(input=plan["input"],expected=plan["expected"],retract=plan["absent"])
        migrated=False
        for kind,ordno in [("in-paper",1),("candidate",101)]:
            content(kind,"First")
            seed(kind,fail=True,extra={"FIGURE_WRITE_SOURCE":"convex"})
            create=approve(seed(kind))
            if not migrated:
                sql((ROOT/"supabase/migrations/20261205001000_figure_batch_generations.sql").read_text())
                migrated=True
                assert approve(seed(kind))==create
                assert sql("select has_schema_privilege('anon','figure_batch_private','usage')")=="f"
            assert seed(kind,create)["mode"]=="applied"
            assert seed(kind,create)["mode"]=="retry"
            getid=f"select convex_id from paper_figures where ordinal={ordno}"
            original=sql(getid);assert original.startswith("pg:")
            content(kind,"Edited")
            edit=approve(seed(kind));assert seed(kind,edit)["mode"]=="applied"
            assert sql(getid)==original
            assert sql(f"select title from paper_figures where ordinal={ordno}")=="Edited"
            content(kind,None);removal=approve(seed(kind));assert removal["retract"]==[ordno]
            seed(kind,{**removal,"retract":[]},fail=True)
            applied=seed(kind,removal);assert applied["retracted"]==1
            assert seed(kind,removal)["mode"]=="retry"
            assert sql(f"select status from paper_figures where ordinal={ordno}")=="retracted"
            # A physical deletion is out-of-band. Never perform it inside the operational seeder.
            sql(f"delete from paper_figures where ordinal={ordno} and status='retracted'")
            assert not sql(getid)
            content(kind,"First")
            seed(kind,create,fail=True)
            assert not sql(getid)
            # A new review of identical bytes after deletion produces a new token.
            recreated=approve(seed(kind));assert recreated["expected"]!=create["expected"]
            assert seed(kind,recreated)["mode"]=="applied"
            assert sql(getid)!=original
        assert sql("select count(*) from paper_figures")=="2"
        assert sql("select count(*) from figure_batch_private.generations")== "1"
        cmd(["createdb","figuretest_regression"])
        local["PGDATABASE"]="figuretest_regression"
        for path in ["20261130000000_init.sql","20261204090000_figure_batches.sql",
                     "20261205001000_figure_batch_generations.sql"]:
            sql((ROOT/"supabase/migrations"/path).read_text())
        sql((ROOT/"supabase/tests/figure_batches.sql").read_text())
        cmd(["python3",ROOT/"supabase/tests/figure_identity.py"])
        print("PASS legacy rollback-only SQL suite and independently connected concurrent retry/identity suite")
        print("PASS both seeder CLIs, two figure kinds, plans, edits, removal approval, tombstones, exact retries, physical deletion and distinct reinsert IDs")
    finally:
        if proxy:proxy.shutdown();proxy.server_close()
        if rest:rest.terminate();rest.wait(timeout=10)
        cmd(["pg_ctl","-D",db,"-m","fast","-w","stop"])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as work:run(Path(work))
