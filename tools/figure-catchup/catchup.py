"""Capture timestamped figure states and conditionally replay a reviewed pair."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import urllib.request

SOURCE = "https://brilliant-panther-471.convex.cloud"
FIELDS = {"_id": "convex_id", "paperSlug": "paper_slug", "ordinal": "ordinal",
          "src": "src", "alt": "alt", "title": "title", "desc": "desc",
          "paperVersion": "paper_version", "citationLabel": "citation_label",
          "status": "status", "addedAt": "added_at"}


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def post(route, payload):
    req = urllib.request.Request(SOURCE + "/api/" + route, json.dumps(payload).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as response:
        raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("Snapshot exceeds 2 MB limit")
    return json.loads(raw)


def capture():
    ts = post("query_ts", {})["ts"]
    result = post("query_at_ts", {"path": "figures:listAll", "args": [{}],
                                  "format": "convex_encoded_json", "ts": ts})
    if result["status"] != "success":
        raise ValueError("Snapshot query failed")
    rows = []
    for slug, group in result["value"].items():
        for row in group:
            if slug != row["paperSlug"] or set(row) - set(FIELDS) - {"_creationTime"}:
                raise ValueError("Unexpected source schema")
            rows.append({v: row.get(k) for k, v in FIELDS.items()})
    raw = base64.b64decode(ts, validate=True)
    if len(raw) != 8:
        raise ValueError("Unexpected timestamp encoding")
    return {"source": SOURCE, "cursor": int.from_bytes(raw, "little"),
            "rows": sorted(rows, key=lambda r: r["convex_id"])}


def index(snap):
    rows = snap["rows"]
    ids = {r["convex_id"]: r for r in rows}
    if (snap["source"] != SOURCE or type(snap["cursor"]) != int or snap["cursor"] <= 0
            or len(rows) > 1000 or len(ids) != len(rows)
            or len({(r["paper_slug"], r["ordinal"]) for r in rows}) != len(rows)
            or any(set(r) != set(FIELDS.values()) or not isinstance(r["convex_id"], str) for r in rows)):
        raise ValueError("Invalid figure snapshot")
    return ids


def plan(before, after):
    old, new = index(before), index(after)
    if after["cursor"] < before["cursor"] or (after["cursor"] == before["cursor"] and old != new):
        raise ValueError("Out-of-order or conflicting capture")
    return {"before": digest(before), "after": digest(after), "removed": sorted(old.keys()-new.keys()),
            "added": sorted(new.keys()-old.keys()), "corrected": sorted(k for k in old.keys() & new.keys()
                                                                        if old[k] != new[k])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="command", required=True)
    cmd.add_parser("capture").add_argument("output", type=Path)
    for name in ("plan", "replay"):
        p = cmd.add_parser(name)
        p.add_argument("before", type=Path)
        p.add_argument("after", type=Path)
        if name == "replay":
            p.add_argument("--approve-plan", required=True)
    args = parser.parse_args()
    if args.command == "capture":
        snap = capture()
        index(snap)
        with args.output.open("x") as dest:
            json.dump(snap, dest, ensure_ascii=False, allow_nan=False)
        return
    a, b = (json.loads(f.read_text()) for f in (args.before, args.after))
    changes = plan(a, b)
    token = digest(changes)
    if args.command == "plan":
        print(json.dumps({**changes, "approve_plan": token}, indent=2))
        return
    if args.approve_plan != token or not os.environ.get("PGDATABASE"):
        raise ValueError("Require exact reviewed plan digest and explicit PGDATABASE")
    # No connection secrets in command args. Hex is safe inside a SQL literal.
    payload = json.dumps({"a": a, "b": b}).encode().hex()
    sql = Path(__file__).with_name("replay.sql").read_text().replace("__PAYLOAD_HEX__", payload)
    subprocess.run(["psql", "-X", "-q", "-v", "ON_ERROR_STOP=1"], input=sql, text=True, check=True)


if __name__ == "__main__":
    main()
