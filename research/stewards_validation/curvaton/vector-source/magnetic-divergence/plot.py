import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

here=Path(__file__).parent
data=json.loads((here/'gaussian-slice.json').read_text())
g=np.array([int(v) for v in data['band']])
power=np.array([v['at_cs_0_002'] for v in data['band'].values()])
slope=data['infrared_log_coefficient']/.002**6
fig,ax=plt.subplots(figsize=(7.3,2.55),layout='constrained')
ax.semilogx(g,power,'o',color='#08695e',ms=6,label='Integrated scalar band')
ax.semilogx(g,power[-1]+slope*np.log(g/g[-1]),color='#225875',lw=1.5,
            label='Analytic logarithmic slope, anchored at the last point',zorder=0)
ax.set(xlabel='Contraction duration ratio  g',ylabel='Helicity-one variance / H⁴',
       ylim=(0,.33))
ax.spines[['top','right']].set_visible(False)
ax.grid(axis='y',alpha=.18)
ax.legend(frameon=False,fontsize=9,loc='upper left')
fig.savefig(here/'magnetic-band.png',dpi=170)
