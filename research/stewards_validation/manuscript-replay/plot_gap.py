"""Plot the four shortest centered windows from the checked numerical log."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parent
runs = (root/'window-results.txt').read_text().split('forward ')[1:]
rows = [np.array([line.split() for line in run.splitlines()[1:5]],float) for run in runs]
np.testing.assert_allclose(*rows,rtol=3e-6,atol=0)
x,k,r,e,s = rows[1].T
zero = float(next(line.split()[-1] for line in runs[1].splitlines() if line.startswith('ratio zero')))
ink,teal,rust = '#142b42','#00686b','#ac401d'
fig,axes = plt.subplots(2,1,figsize=(7,6.6),sharex=True)
fig.subplots_adjust(top=.79,left=.14,right=.95,hspace=.50,bottom=.14)
fig.text(.055,.936,'One signal, two ways to measure the gap',weight='bold',size=16,color=ink)
fig.text(.055,.89,'First correction with increasing squared amplitude  ·  Centered windows',size=10,color=ink)
for ax,series,title in zip(axes,[(k*1e6,e*1e6),(r,s)],
                           ['Absolute gap derivative  (× 10⁻⁶)','Relative gap derivative']):
    ax.set_title(title,loc='left',weight='bold',size=12,color=ink,pad=10)
    ax.axhline(0,color='#849298',lw=1)
    for y,c,marker,name in zip(series,[teal,rust],['o','s'],['Kinetic','Expansion']):
        ax.plot(x*1000,y,c=c,marker=marker,ms=6,lw=1.6,label=name)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=6,colors=ink)
    ax.set_xlim(-.025,1.025)
axes[0].legend(loc='center right',bbox_to_anchor=(1,.53),frameon=False,ncol=2)
axes[0].set_yticks([-1,0,1,2,3])
axes[1].set_yticks([-.1,-.05,0,.05,.1])
axes[1].set_xticks([0,.1,.5,1])
axes[1].set_xlabel('Field half-width  (× 10⁻³)',labelpad=8,color=ink)
axes[1].annotate('Expansion crosses zero\nnear 0.0004905',(zero*1000,0),(.59,.068),
                 arrowprops=dict(arrowstyle='->',color=ink),color=ink,size=10)
fig.text(.055,.027,'Points show computed values. Lines guide the eye. The crossing uses a separate root solve.',
         fontsize=9,color=ink)
fig.savefig(root/'window-gap.png',dpi=175)
