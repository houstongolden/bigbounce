"""Make a point-only figure from the checked slice replay."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

here=Path(__file__).resolve().parent
lines=(here/'slice_pair.txt').read_text().splitlines()
rows=np.array([line.split() for line in lines[1:11]],float)
i=next(i for i,line in enumerate(lines) if line.startswith('halfwidth'))
avg=np.array([line.split() for line in lines[i+1:i+6]],float)
fig,axes=plt.subplots(1,2,figsize=(10,4.6),layout='constrained')
blue,red,ink='#16518a','#b13b19','#202d3a'
for ax in axes:
    ax.spines[['top','right']].set_visible(False)
    ax.axhline(1,ls='--',color='#858d96',lw=1)
    ax.tick_params(colors=ink)
    ax.set_ylim(bottom=0)
ax=axes[0]
for column,color,style,name in [(3,red,'D','Phase chosen again'),(1,blue,'o','Same wave')]:
    ax.scatter(1000*(rows[3:8,0]-rows[5,0]),rows[3:8,column],
               edgecolor=color,facecolor='none' if style=='D' else color,
               s=70 if style=='D' else 25,marker=style,label=name)
ax.set(ylim=(0,4),xlabel='Field offset from reference × 1,000',ylabel='Relative change in the exit pair')
ax.legend(frameon=False,loc='upper left')
ax.set_title('A    Moving the measurement',loc='left',weight='bold')
ax=axes[1]
ax.scatter(avg[:,0]*1000,avg[:,-1],color=blue,s=40)
ax.set(xscale='log',ylim=(0,2.35),xlabel='Field half-width × 1,000',ylabel='Ratio of proper-time RMS values')
ax.set_xticks(avg[:,0]*1000,['0.1','0.5','1','5','10'])
ax.minorticks_off()
for x,y in zip(avg[:,0]*1000,avg[:,-1]):
    ax.annotate(f'{y:.3f}',(x,y),xytext=(0,10),textcoords='offset points',ha='center')
ax.set_title('B    Averaging the same wave',loc='left',weight='bold')
fig.savefig(here/'slice_pair.png',dpi=150)
