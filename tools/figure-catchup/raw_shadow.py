"""Replay exact Convex JSON into the existing private figure shadow."""
import argparse
import base64
import json
import math
import os
from pathlib import Path

from catchup import FIELDS, SOURCE, capture, digest, index, plan, post
from hosted_acceptance import must, query

NS = "figure_catchup_shadow"
META = NS + "_meta"
PROJECT = "bbpgclrvllykqlhasayv"


def read_source():
    snapshot = capture()
    stamp = base64.b64encode(snapshot["cursor"].to_bytes(8, "little")).decode()
    result = post("query_at_ts", {"path": "figures:listAll", "args": [{}],
                                 "ts": stamp, "format": "convex_encoded_json"})
    if result["status"] != "success":
        raise ValueError("Source snapshot expired")
    snapshot["documents"] = sorted((doc for group in result["value"].values() for doc in group),
                                   key=lambda doc: doc["_id"])
    projected(snapshot)
    return snapshot


def projected(snapshot):
    state = {key: snapshot[key] for key in ("rows", "cursor", "source")}
    index(state)
    docs = snapshot["documents"]
    if any(set(d) - (set(FIELDS) | {"_creationTime"}) or
           type(d.get("_creationTime")) not in (float, int) or
           not math.isfinite(d["_creationTime"]) for d in docs):
        raise ValueError("Unknown document field or invalid creation time")
    normalized = [{target: d.get(key) for key, target in FIELDS.items()} for d in docs]
    if normalized != state["rows"]:
        raise ValueError("Raw and normalized capture disagree")
    return state


def metadata(snap):
    return [{"convex_id": d["_id"], "created": d["_creationTime"],
             "omitted": sorted(set(FIELDS) - set(d))} for d in snap["documents"]]


def literal(obj):
    return "convert_from(decode('" + json.dumps(obj,allow_nan=False).encode().hex() + "','hex'),'utf8')::jsonb"


def statement(a,b,bootstrap=False):
    prev, nxt = projected(a), projected(b)
    plan(prev,nxt)
    if a["cursor"] == b["cursor"] and a != b:
        raise ValueError("Different documents at equal cursor")
    old_times = {d["_id"]: d["_creationTime"] for d in a["documents"]}
    if any(old_times.get(d["_id"],d["_creationTime"]) != d["_creationTime"] for d in b["documents"]):
        raise ValueError("Creation time changed for the same identity")
    target = META + ".source_fields"
    view = META + ".raw_figures"
    sql = f"lock table {NS}.paper_figures in share row exclusive mode;\n"
    if bootstrap:
        if a != b:
            raise ValueError("Bootstrap requires identical captures")
        sql += f"""create table {target}(convex_id text primary key references {NS}.paper_figures(convex_id) on delete cascade,
                 created numeric not null, omitted text[] not null);
          alter table {target} enable row level security;
          revoke all on {target} from public,anon,authenticated,service_role;
          """
        mappings = ",".join(f"'{key}', f.{col}" for key,col in FIELDS.items())
        # The inner join deliberately excludes any row lacking original source metadata.
        sql += f"""create view {view} with (security_invoker=true) as
          select f.paper_slug, f.ordinal,
          (jsonb_build_object({mappings},'_creationTime',m.created) - m.omitted) as doc
          from {NS}.paper_figures f join {target} m using(convex_id);
          revoke all on {view} from public,anon,authenticated,service_role;"""
    else:
        sql += f"lock table {target} in share row exclusive mode;"
    def equal(docs):
        return f"""(select coalesce(jsonb_agg(doc order by (doc->>'_id') collate "C"),'[]') from {view})={literal(docs)}"""
    if not bootstrap:
        sql += must(f"""(select case when cursor={b['cursor']} then {equal(b['documents'])}
                    when cursor={a['cursor']} then {equal(a['documents'])} else false end
                    from {META}.checkpoint where singleton)""","Raw baseline or checkpoint drift")
    base = Path(__file__).with_name("replay.sql").read_text()
    assert base.startswith("begin;\n") and base.endswith("commit;\n")
    base = base.removeprefix("begin;\n").removesuffix("commit;\n").replace("public.paper_figures",NS+".paper_figures").replace("figure_migration",META)
    assert "public." not in base
    sql += base.replace("__PAYLOAD_HEX__",json.dumps({"a":prev,"b":nxt}).encode().hex())
    sql += f"""insert into {target} as t select * from jsonb_to_recordset({literal(metadata(b))})
            as x(convex_id text,created numeric,omitted text[]) on conflict(convex_id) do update
            set created=excluded.created,omitted=excluded.omitted where
            (t.created,t.omitted) is distinct from (excluded.created,excluded.omitted);"""
    return sql + must(equal(b["documents"]),"Exact document mismatch") + "drop view current_projection;drop table envelope;"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    subs=parser.add_subparsers(dest="action",required=True)
    subs.add_parser("capture").add_argument("path",type=Path)
    for name in ("plan","apply"):
        p=subs.add_parser(name)
        p.add_argument("before",type=Path);p.add_argument("after",type=Path)
        p.add_argument("--bootstrap",action="store_true")
        if name=="apply": p.add_argument("--approve",required=True)
    args=parser.parse_args()
    if args.action=="capture":
        snap=read_source()
        with os.fdopen(os.open(args.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as output:
            json.dump(snap, output, allow_nan=False)
        return
    a,b=[json.loads(p.read_text()) for p in (args.before,args.after)]
    sql=statement(a,b,args.bootstrap)
    token=digest([a,b,args.bootstrap,PROJECT,NS])
    if args.action=="plan":
        print(json.dumps({"approve":token,"before":a["cursor"],"after":b["cursor"],"rows":len(b["rows"])}))
        return
    if Path("supabase/.temp/project-ref").read_text().strip()!=PROJECT or args.approve!=token:
        raise ValueError("Linked project or approval mismatch")
    query("begin;set local lock_timeout='5s';set local statement_timeout='15s';"+sql+"commit;")


if __name__=="__main__":
    main()
