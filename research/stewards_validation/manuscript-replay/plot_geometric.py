"""Sensitivity to the preparation on the early slice."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

root = Path(__file__).parent
rows = [line.split() for line in (root/'geometric-results.txt').read_text().splitlines()[:4]]
ink,teal,rust = '#172f40','#006b68','#ab4319'
fig,ax = plt.subplots(figsize=(8.5,4.5))
fig.subplots_adjust(left=.235,right=.85,top=.70,bottom=.22)
fig.text(.045,.89,'Matching the incoming wave changes the later residual',color=ink,weight='bold',size=14)
fig.text(.045,.80,'Fifth-order curvature and slope difference at two times  ·  Euclidean norm',color=ink,size=10)
for i,r in enumerate(rows):
    a,b = map(float,r[9:11])
    ax.plot([a,b],[i,i],color='#cad8db',lw=2,zorder=1)
    ax.scatter(a,i,color=teal,s=65,label='Fit to both later times' if not i else None)
    ax.scatter(b,i,color=rust,s=65,marker='D',label='Equal incoming strain and shear' if not i else None)
    ax.text(1.18,i,f'{b/a:,.0f}×',transform=ax.get_yaxis_transform(),ha='right',va='center',color=ink,weight='bold')
ax.set_xscale('log')
ax.set_xlim(7e-9,1e-3)
ax.set_ylim(3.45,-.45)
ax.set_yticks(range(4),[f'{float(r[2]):.2f}   {r[3]}' for r in rows])
ax.tick_params(length=0,pad=8,colors=ink)
ax.grid(axis='x',color='#e1e8e8')
ax.spines[:].set_visible(False)
fig.legend(loc='upper left',bbox_to_anchor=(.02,.765),frameon=False,ncol=2,labelcolor=ink)
fig.text(.045,.04,'Rows give phase in radians and the lower-order condition. Factors compare coefficients in the axial model.',size=9,color=ink)
fig.savefig(root/'geometric.png',dpi=200)
