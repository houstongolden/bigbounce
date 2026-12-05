"""Plot signed contributions from the 72 measured bands and full leave-bin-out refits."""
import csv
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

here=Path(__file__).resolve().parent
d=json.loads((here/'influence.json').read_bytes())
with (here/'band-influence.csv').open() as f:
    rows=list(csv.DictReader(f))
blocks=np.array([float(r['contribution']) for r in rows]).reshape(8,9)
labels=[f"{rows[i]['latitude'].title()} · {rows[i]['cap']} · ℓ={rows[i]['multipole']}" for i in range(0,72,9)]
x=np.arange(9)
ks=[f"{float(r['k']):.3f}" for r in rows[:9]]
fig,(a,b)=plt.subplots(2,1,figsize=(8,6.3),height_ratios=[2.3,1],layout='constrained')
bound=np.max(np.abs(blocks))
im=a.imshow(blocks,aspect='auto',cmap='RdBu_r',norm=TwoSlopeNorm(vcenter=0,vmin=-bound,vmax=bound))
a.set(yticks=range(8),yticklabels=labels,xticks=x,xticklabels=ks)
a.set_title('The two longest-wavelength northern quadrupole bins dominate the signed gap',loc='left',fontsize=12)
fig.colorbar(im,ax=a,shrink=.78,label='Product units')
a.set_xlabel('Wavenumber k (h/Mpc)')
for i,j in [(1,0),(1,1)]:
    a.text(j,i,f'{blocks[i,j]:+.0f}',ha='center',va='center',color='white',fontsize=9,fontweight='bold')
gaps=[d['refits'][f'bin:{i}']['gap'] for i in x]
b.plot(x,gaps,'o-',color='#216782',lw=1.5)
b.axhline(d['gap'],ls=':',color='#6c5e50',label='All bins')
b.set(xticks=x,xticklabels=ks,ylim=(0,max(gaps)*1.23),ylabel='Product gap',xlabel='Wavenumber bin omitted from the refit (h/Mpc)')
b.set_title('The discrepancy survives each one-bin omission',loc='left',fontsize=11)
b.spines[['top','right']].set_visible(False)
b.legend(frameon=False,loc='lower right')
fig.savefig(here/'band-influence.png',dpi=180)
