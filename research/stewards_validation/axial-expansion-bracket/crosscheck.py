"""Test all individual roots before comparing the much smaller signed difference."""
from orientation import trajectory, run, fraction, exit_field, brentq
from pathlib import Path
import json

if not __debug__:
    raise RuntimeError('Run with assertions')
def read(name):
    return [json.loads(line) for line in Path(name).read_text().splitlines()]

points = read('offset.jsonl')
predictions = read('orientation.jsonl')
assert len(points)==24 and len(predictions)==12
assert len({(p['name'],p['kinetic'],p['sign'],p['offset']) for p in points})==24
assert len({(p['model'],p['kinetic'],p['eps']) for p in predictions})==12
s = brentq(lambda u:fraction(u)-.01,0,1e-5,xtol=1e-23)
errors = []
for offset in (0.,-.001,.001):
    phi = exit_field+offset
    for sign in (1,-1):
        selected = [row for row in points if row['sign']==sign and row['offset']==offset]
        assert len(selected)==4
        sample = trajectory(sign*s,phi)
        for row in selected:
            name,k = row['name'],row['kinetic']
            base, mid, small = sorted([p for p in predictions if p['model']==name
                                       and p['kinetic']==k], key=lambda p:-p['eps'])
            assert [p['eps'] for p in (base,mid,small)]==[.01,.001,.0001]
            for p,tol in zip((base,mid,small),(.011,.0011,.00011)):
                assert abs(p['observed_over_leading']-1)<tol
            other = (run(name,k,sample,sign*s,.01,base['a'],phi) if offset
                     else base['positive' if sign>0 else 'negative'])
            errors.append(abs(other-row['r']))
            print(offset,sign,name,k,errors[-1],flush=True)
print('Largest discrepancy',max(errors))
assert max(errors)<1.e-8
