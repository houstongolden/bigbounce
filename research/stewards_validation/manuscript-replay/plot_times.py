"""Compare the residuals of the two fitted phases on the same time grid."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
lines = (root/'sample-fine.txt').read_text().splitlines()
values = np.array([line.split()[1:] for line in lines if line.startswith('grid ')],float)
assert values.shape==(2802,5)
grid = values.reshape(2,1401,5)
np.testing.assert_array_equal(grid[0,:,1],grid[1,:,1])
x = grid[0,:,1]
scores = grid[:,:,2]
for k,score in enumerate(scores):
    i = score.argmax()
    print(grid[k,i])
    for offset in [-10,-1,1,10]:
        print(offset,score[i+offset])
i = scores.min(axis=0).argmax()
print('maximin',x[i],scores[:,i])
ink,teal,rust = '#142434','#00686b','#ac401d'
fig,axes = plt.subplots(2,1,figsize=(7.4,5.1),sharex=True)
fig.subplots_adjust(left=.12,right=.96,top=.75,bottom=.19,hspace=.32)
fig.text(.05,.92,'When does a second sample help?',weight='bold',color=ink,size=16)
fig.text(.05,.85,'Remaining difference after fitting both free coefficients, relative to the original cut',color=ink,size=10)
for ax,y,c in zip(axes,scores,[teal,rust]):
    ax.spines[:].set_visible(False)
    ax.axhline(1,color='#839092',ls='--',lw=.9)
    ax.axvline(-.020392528009241486,color='#839092',lw=.9)
    ax.plot(x,y,color=c,lw=1.7)
    ax.set_xlim(x.min(),x.max())
    ax.set_ylim(0,y.max()*1.45)
    ax.tick_params(length=0,labelsize=9,pad=4,colors=ink)
    ax.plot(x[np.argmax(y)],max(y),'o',color=c,ms=5)
axes[0].text(.99,.84,'Phase 2.3 rad',color=teal,ha='right',transform=axes[0].transAxes)
axes[1].text(.99,.84,'Phase 0.61288 rad',color=rust,ha='right',transform=axes[1].transAxes)
axes[1].set_xlabel('Field at second sample   ·   Exit held fixed',color=ink)
fig.text(.05,.035,'Vertical mark = original cut. Each curve uses its own scale. Larger values mean less cancellation.',size=9,color=ink)
fig.savefig(root/'sample-times.png',dpi=180)
