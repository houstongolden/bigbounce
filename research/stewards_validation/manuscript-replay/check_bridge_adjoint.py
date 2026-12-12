"""Check the eight comparisons and the additional precision and grid controls."""
from pathlib import Path
import math
import sys

if not __debug__:
    raise RuntimeError("enable assertions")
root=Path(__file__).parent
data=Path(sys.argv[1]) if len(sys.argv)>1 else root/'bridge-adjoint.txt'
records={}
for line in data.read_text().splitlines():
    fields=line.split()
    bits,w,m,t=int(fields[0]),float(fields[1]),int(fields[2]),float(fields[3])
    key=(bits,w,m,t)
    assert key not in records
    gain,threshold,err=map(float,(fields[5],fields[7],fields[11]))
    assert math.isclose(gain*threshold,1,rel_tol=1e-14)
    if m>=2:
        assert err<1e-7
    parts=list(map(float,fields[13:]))
    assert len(parts)==4
    records[key]=(gain,*parts)
forward={}
for line in (root/'bridge-sensitivity.txt').read_text().splitlines():
    fields=line.split()
    if fields[0]=='width':
        key=float(fields[1]),float(fields[3])
    if fields[0]=='contributions':
        forward[key]=(float(fields[6]),*map(float,fields[1:5]))
assert len(forward)==8 and len(records)==20
def distance(a,b):
    return max(abs(u/v-1) for u,v in zip(a,b,strict=True))
errors=[]
for (w,t),target in forward.items():
    medium=records[128,w,2,t]
    fine=records[128,w,3,t]
    err=[distance(medium,fine),distance(fine,target),abs(fine[0]/target[0]-1)]
    assert max(err)<1e-7
    errors.append(err)
    if w==.01:
        assert distance(records[192,w,3,t],fine)<1e-10
        assert (128,w,1,t) in records
print("worst relative changes, grid / method / gain",*map(max,zip(*errors)))
print("PASS: eight start-width pairs, four signed contributions each, extra mesh and precision at width 0.01")
