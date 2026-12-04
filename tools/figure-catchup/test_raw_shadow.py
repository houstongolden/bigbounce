"""Exercise real changes in the linked private shadow inside a rolled-back transaction."""
import copy
import json
import sys
from pathlib import Path
from raw_shadow import FIELDS, META, NS, PROJECT, digest, must, projected, query, statement


def advance(a):
    b = copy.deepcopy(a)
    b["cursor"] += 1
    return b


def rebuild(snap):
    snap["documents"].sort(key=lambda d: d["_id"])
    snap["rows"] = [{col:d.get(key) for key,col in FIELDS.items()} for d in snap["documents"]]
    return snap


def main(path):
    if Path("supabase/.temp/project-ref").read_text().strip() != PROJECT:
        raise ValueError("Wrong linked project")
    a=json.loads(Path(path).read_text())
    projected(a)
    b=advance(a)
    original=copy.deepcopy(b["documents"][0])
    doc=b["documents"][0]
    doc["title"] += " [rollback fixture]"
    if "citationLabel" in doc: del doc["citationLabel"]
    else: doc["citationLabel"] = None
    rebuild(b)
    c=advance(b)
    c["documents"].pop(0)
    rebuild(c)
    d=advance(c)
    replacement=copy.deepcopy(original)
    replacement["_id"]="rollback-only-replacement"
    replacement["_creationTime"]+=0.125
    d["documents"].append(replacement)
    rebuild(d)
    table=META+".source_fields"
    view=META+".raw_figures"
    def stored():
        rows=query(f"select doc from {view} order by (doc->>'_id') collate \"C\"")
        return [r["doc"] for r in rows]
    before=stored()
    assert before==a["documents"]
    sql="begin;set local lock_timeout='5s';set local statement_timeout='15s';"
    sql+=statement(a,b)+statement(b,c)+statement(c,d)
    sql+=f"create temp table row_versions as select convex_id,ctid::text as tid from {table};"
    sql+=statement(c,d)
    sql+=must(f"not exists(select 1 from row_versions v full join {table} t using(convex_id) where v.tid is distinct from t.ctid::text)","Retry changed metadata")
    query(sql+"rollback;")
    assert stored()==before
    invalid=advance(a);invalid["documents"][0]["_creationTime"]+=1
    try: statement(a,invalid)
    except ValueError: pass
    else: raise AssertionError("Reassigned creation time")
    print(json.dumps({"exact_rows":len(before),"exact_source_document_sha256":digest(a["documents"]),
                      "correction_omission_delete_reinsert_retry":"verified in rollback transaction",
                      "immutable_creation_time_rejected":True,"rollback_exact":True}))


if __name__=="__main__":
    main(sys.argv[1])
