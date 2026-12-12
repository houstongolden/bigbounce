"""Display dependence on the weight and on the interval for one incoming ray."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator
a=np.loadtxt('augmented-gain.txt',skiprows=1)
b=np.loadtxt('augmented-proper.txt',skiprows=6,max_rows=54)
assert a.shape==(54,8) and b.shape==(54,7)
fig,axes=plt.subplots(1,2,figsize=(10,4.6),sharey=True)
ink='#19374B'
for ax,j,title in zip(axes,[5,4],['Entry to exit','Crossing to exit']):
    for mu,color,mark,label in [(1e-6,'#AA4420','o','−6'),(1e-4,'#006D68','s','−4'),(.01,'#514C98','^','−2')]:
        r=a[(a[:,0]==45)&(a[:,2]==mu)]
        v=b[(b[:,0]==45)&(b[:,2]==mu)]
        assert len(r)==6
        np.testing.assert_allclose(r[:,j],v[:,j],rtol=1e-5)
        ax.loglog(r[:,1],r[:,j],marker=mark,markersize=6,color=color,lw=1.45,label=r'$\mu=10^{'+label+'}$')
    ax.set_xticks([1e-8,1e-4,1,1e4])
    ax.set_title(title,loc='left',color=ink,weight='bold',pad=13)
    ax.set_xlabel('Incoming wave number / |H at entry|',color=ink)
    ax.grid(axis='y',color='#E5EBEE')
    ax.spines[:].set_visible(False)
    ax.tick_params(colors=ink,length=0,pad=6)
    ax.set_ylim(.8,7e5)
    ax.yaxis.set_major_locator(LogLocator(numticks=8))
axes[0].set_ylabel('Maximum amplitude ratio',color=ink)
fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',ncol=3,frameon=False)
fig.subplots_adjust(top=.78,left=.09,right=.98,wspace=.12,bottom=.17)
fig.savefig('augmented-gain.png',dpi=150)
