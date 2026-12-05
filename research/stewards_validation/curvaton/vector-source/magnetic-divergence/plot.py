import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

here=Path(__file__).parent
data=json.loads((here/'gaussian-slice.json').read_text())
g=np.array([int(v) for v in data['band']])
power=np.array([v['at_cs_0_002'] for v in data['band'].values()])
fig,ax=plt.subplots(figsize=(7.3,2.55),layout='constrained')
ax.semilogx(g,power,'o-',color='#08695e',ms=5,label='Real growing mode, flat endpoint power')
vacuum=json.loads((here/'vacuum-slice.json').read_text())
vp=np.array([vacuum['rows'][str(k)]['at_cs_0_002'] for k in g])
ax.semilogx(g,vp,'s-',color='#834200',ms=5,label='Positive-frequency vacuum, exact endpoint power')
ax.set(xlabel='Contraction duration ratio  g',ylabel='Helicity-one variance / H⁴',
       ylim=(0,1.0))
ax.spines[['top','right']].set_visible(False)
ax.grid(axis='y',alpha=.18)
ax.legend(frameon=False,fontsize=9,loc='upper left')
fig.savefig(here/'magnetic-band.png',dpi=170)
