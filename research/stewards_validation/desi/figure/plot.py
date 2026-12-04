"""From figure/ run python plot.py using matplotlib; validates pinned input bytes."""
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
for line in (here/'INPUTS.sha256').read_text().splitlines():
    expected, name = line.split()
    assert hashlib.sha256((here/name).read_bytes()).hexdigest()==expected
obs = json.loads((here.parent/'pilot/observed-results.json').read_text())
window = json.loads((here.parent/'window/results.json').read_text())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':14,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.spines.left':False})
fig = plt.figure(figsize=(5.6,8),dpi=170,facecolor='white')
fig.text(.06,.955,'DESI quasar latitude splits',size=21,weight='bold')
fig.text(.06,.89,'Observed quasars removed',size=17,weight='bold')
fig.text(.06,.85,'Narrowing 0.8 < z < 3.1 to 0.8 < z < 2.1',size=12)
ax = fig.add_axes([.34,.585,.51,.225])
keys = [(cap,side) for cap in ('NGC','SGC') for side in ('low','high')]
vals = [100*obs[cap]['comparisons'][side]['fraction_removed'] for cap,side in keys]
rows = list(range(4))
ax.barh(rows,vals,height=.50,color='#28706b')
ax.set_yticks(rows,[f'{cap} · {side}' for cap,side in keys])
ax.set_xlim(0,32)
ax.set_xticks([0,10,20,30],['0','10','20','30%'])
for y,v in enumerate(vals):
    ax.text(v+.45,y,f'{v:.2f}%',va='center',size=12)
ax.invert_yaxis()
fig.text(.06,.475,'Injected wave response',size=17,weight='bold')
fig.text(.06,.435,'Mock 1 random footprint, 0.8 < z < 2.1',size=12)
fig.text(.06,.404,'Cosine along x at k = 0.002 h/Mpc',size=12)
bx = fig.add_axes([.34,.185,.51,.178])
values = [window[s]['x002']['amplitude'] for s in ('low','high','full')]
bx.barh(range(3),values,height=.5,color='#944f39')
bx.set_yticks(range(3),['Low latitude','High latitude','Full footprint'])
bx.set_xlim(0,.60)
bx.set_xticks([0,.2,.4,.6],['0','0.2','0.4','0.6'])
for y,v in enumerate(values):
    bx.text(v+.01,y,f'{v:.3f}',va='center',size=12)
bx.invert_yaxis()
bx.set_xlabel('Self-response magnitude',fontsize=12)
for axis in (ax,bx):
    axis.tick_params(axis='y',length=0,pad=8,labelsize=12)
    axis.tick_params(axis='x',length=3,labelsize=11)
fig.text(.06,.056,'High latitude: |b| > 40°. NGC / SGC: north / south caps.',size=10)
fig.savefig(here/'desi-latitude.png')
