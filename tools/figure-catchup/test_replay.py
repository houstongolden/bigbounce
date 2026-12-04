"""Disposable DB integration test. Run against a new empty local database."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from catchup import digest, plan

HERE = Path(__file__).parent
base = json.loads(Path(sys.argv[1]).read_text())
assert os.environ["PGHOST"].startswith("/") and os.environ["PGDATABASE"].startswith("figuretest_")
def sql(query):
    return subprocess.check_output(["psql", "-XAt", "-v", "ON_ERROR_STOP=1"], input=query, text=True).strip()

def state():
    return json.loads(sql("""select json_agg(to_jsonb(f)-'id'-'inserted_at' order by convex_id collate "C")
                           from public.paper_figures f;"""))

fields = ",".join('"' + key + '"' for key in base["rows"][0])
sql("create unique index figure_test_key on public.paper_figures(paper_slug,ordinal);")
raw = json.dumps(base["rows"]).encode().hex()
sql(f"insert into public.paper_figures({fields}) select {fields} from jsonb_populate_recordset("
    f"null::public.paper_figures,convert_from(decode('{raw}','hex'),'UTF8')::jsonb)")
after = copy.deepcopy(base)
after["cursor"] += 1
after["rows"].pop(2)
after["rows"][0]["desc"] += " (test correction)"
after["rows"][1]["status"] = "retracted"
replaced = after["rows"].pop(3)
after["rows"].append(dict(replaced, convex_id="test-replacement"))
after["rows"].sort(key=lambda r:r["convex_id"])
def replay(a,b,expected=True):
    with TemporaryDirectory(dir=os.environ["PGHOST"]) as d:
        paths = [Path(d)/f for f in ("a.json","b.json")]
        for p,doc in zip(paths,(a,b)):
            p.write_text(json.dumps(doc))
        run = subprocess.run([sys.executable,str(HERE/"catchup.py"),"replay",*paths,
                              "--approve-plan",digest(plan(a,b))], capture_output=True,text=True)
        assert (run.returncode==0)==expected, run.stderr
replay(base,after,False)
replay(base,base)
replay(base,after)
assert state()==after["rows"]
replay(base,after)
replay(base,base,False)
sql("update public.paper_figures set title='independent destination edit' where convex_id='test-replacement'")
drifted = state()
replay(base,after,False)
assert state()==drifted
print(json.dumps({"initial_rows":len(base["rows"]),"initial_row_digest":digest(base["rows"]),
                  "final_rows":len(after["rows"]),"final_row_digest":digest(after["rows"]),
                  "changes":plan(base,after),"final_matches":True,"retry_stale_drift_checks":True},indent=2))
