"""Reconstruct every threshold, trial count and finite-grid summary from stored scores."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

here=Path(__file__).resolve().parent
report=json.loads((here/'results.json').read_text())
scores=defaultdict(list)
with (here/'scores.csv').open() as f:
    for row in csv.DictReader(f):
        group=scores[row['phase'],int(row['cell'])]
        assert len(group)==int(row['trial'])
        group.append(float(row['score']))
assert len(scores)==22
pooled=[]
uppers=[]
p=.6827
for i in range(12):
    sample=sorted(scores['train',i])
    assert len(sample)==128
    pooled.extend(sample)
    uppers.append(sample[report['order_rank']-1])
# Check the simultaneous confidence bound independently of SciPy.
def tail(k):
    return sum(math.comb(128,j)*p**j*(1-p)**(128-j) for j in range(k,129))
rank=report['order_rank']
assert 12*tail(rank)<=.05<12*tail(rank-1)
mult=report['multipliers']
assert mult==dict(original=1.,pooled=sorted(pooled)[math.ceil((len(pooled)+1)*p)-1],protected=max(uppers))
for i,item in enumerate(report['evaluation']):
    s=scores['test',i]
    assert len(s)==256
    for name,cut in mult.items():
        entry=item['coverage'][name]
        assert entry['covered']==sum(x<=cut for x in s)
        assert entry['gained_vs_original']==sum(1<x<=cut for x in s)
        assert entry['lost_vs_original']==sum(cut<x<=1 for x in s)
for name,cut in mult.items():
    sets=[[j for j,x in enumerate(trial) if x<=cut] for cell in report['grid_scores'] for trial in cell]
    assert len(sets)==42
    assert report['precision'][name]==dict(datasets=42,mean_points=sum(map(len,sets))/42,
        edges=sum(0 in x or 12 in x for x in sets),empty=sum(not x for x in sets),
        disconnected=sum(bool(x) and x[-1]-x[0]+1!=len(x) for x in sets))
print('Verified 4,096 scores, twelve calibration bounds, thirty coverages and 42 three-rule inversions.')
