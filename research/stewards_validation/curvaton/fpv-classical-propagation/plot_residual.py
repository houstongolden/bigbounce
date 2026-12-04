"""Render the archived trajectories only. Run from this directory."""
import csv
import matplotlib.pyplot as plt
import numpy as np

series={}
with open('trajectories.csv') as f:
    for row in csv.DictReader(f):
        key=(float(row['k_over_aH_initial']),row['seed'],row['mass'])
        series.setdefault(key,[]).append([float(val) for val in list(row.values())[4:]])
fig,axes=plt.subplots(1,2,figsize=(7.2,2.65),sharey=True)
for ax,seed in zip(axes,['displacement','velocity']):
    for method,color in [('printed','#904400'),('minus18','#12617b')]:
        for k,style in [(1/16,'-'),(1/4,'--'),(1,':')]:
            difference=np.abs(np.array(series[k,seed,method])-series[k,seed,'GR']).max(axis=1)
            ax.semilogy(np.linspace(1,2,41)[1:],difference[1:],style,color=color,lw=1.8)
    ax.axhline(1e-6,color='#595959',lw=.9)
    ax.set(title=seed.capitalize()+' seed',xlabel='Elapsed cosmic time  $t/t_*$')
    ax.spines[['right','top']].set_visible(False)
axes[0].set_ylabel('Maximum component difference')
fig.tight_layout()
fig.savefig('residual.pdf',bbox_inches='tight')
