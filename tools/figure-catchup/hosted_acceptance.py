"""Run a rollback-only replay rehearsal from a linked Supabase CLI directory."""
import copy
import json
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile

from catchup import capture, digest, index

HERE = Path(__file__).parent
NS = "figure_catchup_acceptance"
META = NS + "_meta"


def query(sql):
    # Avoid placing figure data in argv. Temp SQL lives only in the operator's directory.
    with NamedTemporaryFile(mode="w", dir=".", suffix=".sql") as f:
        f.write(sql)
        f.flush()
        run = subprocess.run(["supabase", "db", "query", "--linked", "-o", "json", "-f", f.name],
                             check=True, capture_output=True, text=True)
    return json.loads(run.stdout)["rows"]


def must(condition, message):
    return f"do $$ begin if ({condition}) is not true then raise exception '{message}'; end if; end $$;\n"


def replay(a, b):
    template = (HERE / "replay.sql").read_text()
    assert template.startswith("begin;\n") and template.endswith("commit;\n")
    # Substitute only the two schema-qualified targets. No public writes, locks or grants.
    sql = template.removeprefix("begin;\n").removesuffix("commit;\n")
    sql = sql.replace("public.paper_figures", NS + ".paper_figures").replace("figure_migration", META)
    assert "public." not in sql
    payload = json.dumps({"a": a, "b": b}).encode().hex()
    return sql.replace("__PAYLOAD_HEX__", payload) + "drop view current_projection; drop table envelope;\n"


def main():
    a = capture()
    index(a)
    b = copy.deepcopy(a)
    b["cursor"] += 1
    b["rows"].pop()
    b["rows"][0]["desc"] += " [isolated correction]"
    summary_sql = f"""select to_regnamespace('{NS}')::text as shadow,
      to_regnamespace('{META}')::text as meta, count(*) as rows,
      encode(sha256(convert_to(jsonb_agg(to_jsonb(f) order by id)::text,'UTF8')),'hex') as physical_sha,
      (select count(*) from public.figure_batch_receipts) as batch_receipts
      from public.paper_figures f"""
    before = query(summary_sql)[0]
    assert before["shadow"] is None and before["meta"] is None
    # No IF NOT EXISTS: never reuse another operator's namespace.
    sql = f"""begin;
      set local statement_timeout='15s';
      create schema {NS};
      create schema {META};
      revoke all on schema {NS},{META} from public,anon,authenticated;
      create table {NS}.paper_figures (like public.paper_figures including all);
      insert into {NS}.paper_figures overriding system value select * from public.paper_figures;
      select setval(pg_get_serial_sequence('{NS}.paper_figures','id'),
         (select max(id) from {NS}.paper_figures));
      """
    sql += replay(a, a) + replay(a, b)
    # PostgreSQL physical row versions (ctid) witness an actual idempotent retry.
    sql += f"create temp table retry_state as select convex_id,ctid::text as tid from {NS}.paper_figures;"
    sql += replay(a, b)
    sql += must(f"(select count(*) from {NS}.paper_figures)={len(b['rows'])}", "Removal failed")
    sql += must(f"""not exists(select 1 from retry_state r full join {NS}.paper_figures f
                using(convex_id) where r.tid is distinct from f.ctid::text)""","Retry wrote rows")
    sql += must(f"(select cursor from {META}.checkpoint)={b['cursor']}", "Cursor mismatch")
    for role in ("anon", "authenticated"):
        sql += must(f"not has_schema_privilege('{role}','{META}','USAGE') and "
                    f"not has_schema_privilege('{role}','{NS}','USAGE') and "
                    f"not has_table_privilege('{role}','{META}.checkpoint','SELECT')", "Access leak")
        sql += f"""set local role {role};
         do $$begin begin perform 1 from {META}.checkpoint;
         raise exception 'Unexpected accessible checkpoint'; exception when insufficient_privilege then null;
         end; end$$; reset role;"""
    sql += "rollback;"
    query(sql)
    after = query(summary_sql)[0]
    assert after == before
    print(json.dumps({"source_cursor": a["cursor"], "source_rows": len(a["rows"]),
                      "source_projection_sha256": digest(a["rows"]),
                      "synthetic_rows": len(b["rows"]), "synthetic_projection_sha256": digest(b["rows"]),
                      "source_versions": sorted({r["paper_version"] for r in a["rows"]}),
                      "before_and_after": after, "retry_unchanged_ctids": True,
                      "anon_and_authenticated_checkpoint_read_denied": True,
                      "transaction_rolled_back": True}, indent=2))


if __name__ == "__main__":
    main()
