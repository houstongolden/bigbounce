"""Rehearse the public Activity projection through local PostgreSQL and PostgREST."""
import base64
import hashlib
import hmac
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time
from urllib.request import Request, urlopen

site = Path(__file__).resolve().parents[1]
migrations = site.parent / "supabase/migrations"
postgrest = os.environ["POSTGREST"]


def port():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
    root = Path(temp)
    db_port, rest_port = port(), port()
    env = dict(os.environ, PGHOST="127.0.0.1", PGPORT=str(db_port), PGUSER="postgres",
               PGDATABASE="postgres")
    cmd = ["psql", "-XqAt", "-v", "ON_ERROR_STOP=1"]

    def query(sql):
        return subprocess.check_output(cmd + ["-c", sql], env=env, text=True).strip()

    subprocess.run(["initdb", "-A", "trust", "-U", "postgres", "-D", root/"db"], check=True,
                   stdout=subprocess.DEVNULL)
    subprocess.run(["pg_ctl", "-D", root/"db", "-l", root/"pg.log", "-o",
                    f"-h 127.0.0.1 -k {root} -p {db_port}", "-w", "start"],
                   check=True, stdout=subprocess.DEVNULL)
    gateway = None
    try:
        query("create role anon; create role authenticated; create role service_role;")
        for name in ["20261130000000_init.sql", "20261205201500_public_activity_snapshot.sql"]:
            subprocess.run(cmd + ["-f", migrations/name], env=env, check=True, stdout=subprocess.DEVNULL)
        assert query("select has_function_privilege('authenticated','public_activity_snapshot(integer)','execute')") == "f"
        assert query("select has_table_privilege('anon','paper_versions','insert')") == "f"
        secret = "public-activity-loopback-only-key-at-least-32-bytes"
        def encode(payload):
            return base64.urlsafe_b64encode(json.dumps(payload).encode()).rstrip(b"=")
        unsigned = b".".join((encode({"alg": "HS256", "typ": "JWT"}), encode({"role": "anon"})))
        signature = base64.urlsafe_b64encode(hmac.new(secret.encode(), unsigned, hashlib.sha256).digest()).rstrip(b"=")
        token = (unsigned + b"." + signature).decode()
        config = dict(env, PGRST_JWT_SECRET=secret, PGRST_DB_URI=f"postgres://postgres@127.0.0.1:{db_port}/postgres",
                      PGRST_DB_ANON_ROLE="anon", PGRST_DB_SCHEMAS="public",
                      PGRST_SERVER_HOST="127.0.0.1", PGRST_SERVER_PORT=str(rest_port),
                      PGRST_DB_MAX_ROWS="1")
        endpoint = f"http://127.0.0.1:{rest_port}"

        def snapshot(limit):
            request = Request(endpoint + "/rpc/public_activity_snapshot",
                              json.dumps({"p_limit": limit}).encode(),
                              {"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
            with urlopen(request, timeout=4) as response:
                return json.load(response)

        with (root/"rest.log").open("w") as log:
            gateway = subprocess.Popen([postgrest], env=config, stdout=log, stderr=subprocess.STDOUT)
        for _ in range(100):
            try:
                empty = snapshot(10)
                break
            except OSError:
                if gateway.poll() is not None:
                    raise RuntimeError((root/"rest.log").read_text())
                time.sleep(.05)
        else:
            raise RuntimeError((root/"rest.log").read_text())
        assert empty["events"] == [] and empty["summary"]["paperVersions"] == 0
        query("""
        insert into papers(slug,number,title,short_title,target_journal,status,tex_path,site_pdf_path,focus_areas)
          values ('paper-1','1','Paper','Paper','PRD','in-revision','paper.tex','/paper.pdf','[]'),
                 ('paper-a3m','A3','Flagship','Flagship','PRD','in-revision','a3.tex','/a3.pdf','[]');
        insert into paper_versions(paper_slug,version,datestamp,tex_commit,pdf_md5,pdf_pages,pdf_size_bytes,changelog,created_at)
          values ('paper-1','v1.2.3','date','secretCommit','secretMD5',1,1,'secretChangelog',1735776000000),
                 ('paper-a3m','v3M.0.26','date','a','b',1,1,'',1735776000000),
                 ('paper-unregistered','secretNumber','date','secretCommit','secretMD5',1,1,'secretChangelog',1735776000000);
        insert into r_rounds(paper_slug,paper_version_reviewed,round_label,source,vendors,dispatched_at,completed_at,prompt_text)
          values ('paper-1','v1.2.3','secretLabel','direct','["secretVendor"]',1735776000000,1735776000001,'secretPrompt');
        insert into findings(round_id,paper_slug,reviewer_name,finding_id,classification,location,claim,proposed_fix,closure_status,closed_at)
          values ('secretRound','paper-1','secretReviewer','secretFinding','MAJOR','secretLocation','secretClaim','secretFix',
                  'closed-by-truth-audit-falsification',1735776000002);
        insert into pathc_caveats(paper_slug,label,description,status,closed_at)
          values ('paper-1','secretLabel','secretCaveat','closed',1735776000003);
        insert into pods(pod_id,name,status,gpu,volume_gb,container_gb,hourly_cost_usd,started_at,stopped_at,total_cost_usd,purpose,
                         artifacts_backed_up,backup_locations,last_synced_at)
          values('secretPod','secretName','exited','secretGPU',5,10,1,1735776000004,1735776000005,2,
                 'secretPurpose',true,'["secretBackup"]',1735776000005);
        """)
        result = snapshot(300)
        events = result["events"]
        assert len(events) == 8 and "secret" not in json.dumps(result)
        assert [row["kind"] for row in events] == [
            "pod_stop", "pod_start", "caveat_close", "finding_audit_close", "r_round_done", "r_round", "version_bump", "version_bump"
        ]
        assert events[-2]["headline"] == "Version v1.2.3 released"
        assert events[-1]["paperSlug"] == "paper-a3m"
        assert result["summary"] == {"paperVersions": 2, "rRounds": 1,
                                     "findings": {"total": 1, "open": 0, "closed": 1},
                                     "caveats": {"total": 1, "open": 0, "closed": 1},
                                     "pods": {"total": 1, "running": 0}}
        assert snapshot(2)["events"] == events[:2]
        assert snapshot(-2)["events"] == []
        query("""
           insert into paper_versions(paper_slug,version,datestamp,tex_commit,pdf_md5,pdf_pages,pdf_size_bytes,changelog,created_at)
             select 'paper-1','v1.2.4','date','a','b',1,1,'',1735776000010+i from generate_series(1,320)i;
        """)
        capped = snapshot(10000)
        assert len(capped["events"]) == 300 and capped["summary"]["paperVersions"] == 322
        print("PostgreSQL and PostgREST: empty, deterministic order, bounded results, redaction, grants and count semantics passed.")
        if os.environ.get("VERIFY_ACTIVITY_PAGE") == "1":
            verifier = Path(__file__).with_name("verify-activity-page.py")
            subprocess.run(["python3", verifier, endpoint], env=dict(os.environ, ACTIVITY_TEST_ANON_JWT=token), check=True)
    finally:
        if gateway is not None:
            gateway.terminate()
            gateway.wait(timeout=5)
        subprocess.run(["pg_ctl", "-D", root/"db", "-m", "fast", "-w", "stop"], check=True,
                       stdout=subprocess.DEVNULL)
