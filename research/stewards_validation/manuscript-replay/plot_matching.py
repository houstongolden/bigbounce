"""Compare constrained two-event fits and the unused event in each example."""
from pathlib import Path
import matplotlib.pyplot as plt

root = Path(__file__).parent
rows = [r.split() for r in (root/'matching.txt').read_text().splitlines()]
def lookup(i):
    matches = [r for r in rows if r[0]=='DOP853' and r[4]=='AC']
    r = matches[i]
    f = next(a for a in rows if a[:4]==r[:4] and a[4]=='fifth')
    return [float(r[8]),float(f[9]),float(r[9]),float(r[10])]

ink,teal,rust='#172f40','#006b68','#ab4319'
fig,ax = plt.subplots(figsize=(9,4.9))
fig.subplots_adjust(left=.23,right=.96,bottom=.22,top=.70)
fig.text(.045,.9,'Which incoming waves can hide the difference?',size=16,weight='bold',color=ink)
fig.text(.045,.815,'Seventh-order residual norm   /   Equal sixth-order area and kinetic ratio in modes 2 and 4',size=10,color=ink)
for k,(name,color,marker) in enumerate([('Fixed',ink,'s'),('Mode 5 free','#73639a','D'),
                                       ('Modes 1 + 5 free',teal,'o'),('Same fit at B',rust,'^')]):
    ax.scatter([lookup(i)[k] for i in range(4)],range(4),label=name,c=color,marker=marker,s=64,zorder=2)
ax.set_xscale('log')
ax.set_xlim(1e-17,1e-2)
ax.set_ylim(3.45,-.45)
ax.set_xticks([10.**k for k in range(-16,-1,2)])
ax.set_yticks(range(4),['2.30   kinetic','2.30   expansion','0.61   kinetic','0.61   expansion'])
ax.tick_params(length=0,pad=8,colors=ink)
ax.grid(axis='x',color='#e1e8e8')
ax.spines[:].set_visible(False)
fig.legend(loc='upper left',bbox_to_anchor=(.035,.785),frameon=False,ncol=4,labelcolor=ink)
fig.text(.045,.047,'First three symbols use A and C together. Triangles show B alone after fitting both modes. Fifth order remains.',size=9,color=ink)
fig.savefig(root/'matching.png',dpi=200)
