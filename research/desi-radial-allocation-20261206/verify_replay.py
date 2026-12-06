"""Separate numerical replay equality from expected machine-timing variation."""
import json
from pathlib import Path
import sys


def read(path):
    item=json.loads(Path(path).read_text())
    timing=item.pop("per_draw_seconds")
    return item,timing


original,original_time=read(sys.argv[1])
replay,replay_time=read(sys.argv[2])
assert original==replay
receipt={"numerical_payload_exact":True, "allocation_paint_seconds":{}}
for name,(n,m) in original["allocations"].items():
    receipt["allocation_paint_seconds"][name]=[
        sum(t[0][:n])+sum(t[1][:m]) for t in (original_time,replay_time)]
print(json.dumps(receipt,indent=2))
