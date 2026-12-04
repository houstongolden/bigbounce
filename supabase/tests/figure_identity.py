"""Run against an empty socket-only figuretest_* database with the batch RPC installed."""
import json
import os
import subprocess
import time
import uuid

if not os.environ.get("PGHOST", "").startswith("/") or not os.environ.get("PGDATABASE","").startswith("figuretest_"):
    raise RuntimeError("Require a disposable local figuretest database")
cmd = ["psql", "-XqAtv", "ON_ERROR_STOP=1"]
def sql(statement):
    return subprocess.check_output(cmd, input=statement, text=True).strip()

assert sql("select count(*) from public.paper_figures") == "0"
legacy = "opaque-existing-legacy-id"
sql(f"""insert into public.paper_figures(convex_id,paper_slug,ordinal,src,alt,title,"desc",paper_version,status,added_at)
        values('{legacy}','paper-2',1,'s','a','legacy','d','v1','in-paper',1)""")
rows = [dict(paperSlug="paper-2", ordinal=101, src="s", alt="a", title="Candidate", desc="d",
             paperVersion="v1", status="candidate")]
def rpc(rows, expected="null"):
    return f"select public.sync_figure_batch('paper-2','candidate','{json.dumps(rows)}','{{}}',{expected});"

plan = json.loads(sql("set role service_role;"+rpc(rows)))
request = rpc(rows, "'" + plan["expected"] + "'")
first = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
second = None
try:
    first.stdin.write("begin; set role service_role;"+request+"\n"); first.stdin.flush()
    assert json.loads(first.stdout.readline())["mode"] == "applied"
    name = "figure_wait_" + uuid.uuid4().hex
    second = subprocess.Popen(cmd + ["-c", "set role service_role;"+request],
                              env={**os.environ,"PGAPPNAME":name}, stdout=subprocess.PIPE, text=True)
    for _ in range(100):
        if sql(f"select count(*) from pg_stat_activity where application_name='{name}' and wait_event_type='Lock'") == "1":
            break
        time.sleep(.03)
    else: raise AssertionError("Second writer never waited on first transaction")
    first.stdin.write("commit;\n");first.stdin.close()
    assert first.wait(timeout=5) == 0
    result, _ = second.communicate(timeout=5)
    assert second.returncode == 0 and json.loads(result)["mode"] == "retry"
finally:
    for proc in [first,second]:
        if proc and proc.poll() is None:
            proc.kill();proc.wait()

native = sql("select convex_id from public.paper_figures where ordinal=101")
assert native.startswith("pg:") and uuid.UUID(native[3:]).version == 4
assert sql("select count(*) from public.figure_batch_receipts") == "1"
assert json.loads(sql("set role service_role;"+request))["mode"] == "retry"
rows[0]["title"] = "Changed"
plan = json.loads(sql("set role service_role;"+rpc(rows)))
sql("set role service_role;"+rpc(rows, "'" + plan["expected"] + "'"))
assert sql(f"select title from public.paper_figures where convex_id='{native}'") == "Changed"
assert sql(f"select title from public.paper_figures where convex_id='{legacy}'") == "legacy"
assert sql("select count(*) from public.paper_figures") == "2"
print("PASS: two simultaneous SQL clients; one new opaque ID; retry and update retain identity; legacy ID resolves")
