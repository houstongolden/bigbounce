"""Compare achieved average set size with a feasible-witness information bound."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

here = Path(__file__).resolve().parent
floor = json.loads((here/'results.json').read_bytes())['results']
physical = json.loads((here.parent/'physical-confidence-set/results.json').read_bytes())['cells']
fig, ax = plt.subplots(figsize=(7.4,3.8),layout='constrained')
for j,cell in enumerate(floor):
    vals = [p for p in physical if p['truth']==cell['truth']]
    ax.scatter(100*cell['expected_fraction_lower_bound'],j-.12,s=54,color='#153f52',marker='D',
               label='Guaranteed lower bound' if j==0 else None,zorder=3)
    for n,color,offset in [(16,'#a85422',.0),(401,'#558072',.12)]:
        if vals:
            v=next(p for p in vals if p['n']==n)
            ax.scatter(100*v['retained_fraction'],j+offset,s=60,color=color,
                       label=f'Physical set, {n} training draws' if j==0 else None,zorder=3)
ax.axvline(50,ls=':',lw=1.2,color='#73777a')
ax.set(yticks=range(4),yticklabels=['Interior · zero contrast','Interior · +100 contrast',
       'Low region unresponsive','Both regions unresponsive'],xlim=(0,100),ylim=(3.45,-.6),
       xlabel='Expected share of 601 contrast values retained (%)')
ax.set_title('Unresponsive tracers impose a floor on uncertainty',loc='left',fontsize=14)
ax.legend(frameon=False,ncol=2,fontsize=8,loc='upper center',bbox_to_anchor=(.45,-.17))
ax.spines[['top','right']].set_visible(False)
fig.savefig(here/'information-bound.png',dpi=180)
