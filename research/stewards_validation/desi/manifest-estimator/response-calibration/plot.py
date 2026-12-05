"""Render the sensitivity of the development fit to opposite tracer-response shifts."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

here = Path(__file__).resolve().parent
r = json.loads((here/'results.json').read_bytes())
fig, ax = plt.subplots(figsize=(7.1, 4.15), layout='constrained')
shift = np.linspace(-.12,.12,241)
for key,label,color in [('identity','Equal weights','#b35d18'),('joint','Joint covariance','#226581'),
                        ('block_diagonal','Cross-region blocks removed','#785382')]:
    case = r['cases'][key]
    bl,bh = case['b']
    ul,uh = case['u']
    difference = uh/(bh-1.6+shift) - ul/(bl-1.6-shift)
    ax.plot(shift, difference, label=label, color=color, lw=2.6)
    ax.plot(case['symmetric_shift_at_zero'],0,'o',color=color,ms=5)
ax.axhline(0,color='#515961',linewidth=.8,zorder=0)
ax.axvline(0,color='#a1aab0',linewidth=.8,zorder=0)
ax.axvspan(-.1,.1,color='#7390aa',alpha=.09,zorder=0)
ax.set(xlabel='Opposite response shift ε  (low p = 1.6 + ε, high p = 1.6 − ε)',
       ylabel='Fitted high minus low amplitude',xlim=(-.12,.12))
ax.spines[['top','right']].set_visible(False)
ax.legend(frameon=False,loc='upper left',fontsize=9)
ax.set_title('The same 72 predicted bandpowers admit different contrasts',loc='left',fontsize=13,pad=10)
fig.savefig(here/'response-sensitivity.png',dpi=180)
