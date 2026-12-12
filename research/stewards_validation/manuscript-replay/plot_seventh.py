"""Formal seventh-order diagnostic, without an assumed remainder bound."""
from check_seventh import data,root,times,norm
import numpy as np
import matplotlib.pyplot as plt

ink,teal,rust='#172f40','#006b68','#ab4319'
fig,axes = plt.subplots(1,2,figsize=(8,4.8),sharey=True)
fig.subplots_adjust(left=.105,right=.95,top=.70,bottom=.27,wspace=.1)
fig.text(.05,.91,'How much does the next term change the fit?',size=15,weight='bold',color=ink)
fig.text(.05,.827,'Residual fraction relative to its fifth-order value  ·  Initial adjustments held fixed',size=10,color=ink)
eps = np.geomspace(.001,.1,301)
for ax,theta in zip(axes,['2.3','0.6128801228754006']):
    ax.axhline(1,ls='--',color='#859198',lw=1)
    for name,color,style in [('kinetic',teal,'-'),('expansion',rust,'--')]:
        def size(kind):
            v = np.array([data['DOP853',theta,name,kind,t] for t in times])
            return norm(v[:,:2]+eps[:,None,None]**2*v[:,2:],axis=(1,2))/norm(v[:,:2])
        ratio = size('joint')/size('base')
        ax.plot(eps,ratio,color=color,ls=style,lw=2.3,label=name.title())
    ax.set_xscale('log')
    ax.set_xticks([.001,.01,.1],['0.001','0.01','0.1'])
    ax.set_yticks([1,2,4,6,8])
    ax.set_ylim(.6,8.4)
    ax.set_title('Phase '+format(float(theta),'.5g')+' rad',loc='left',color=ink,fontsize=11)
    ax.tick_params(which='both',length=0,pad=6,colors=ink)
    ax.spines[:].set_visible(False)
axes[0].legend(title='Second order',loc='upper left',frameon=False,fontsize=9,title_fontsize=9)
fig.text(.5,.15,'Wave amplitude  ·  logarithmic scale',ha='center',size=10,color=ink)
fig.text(.05,.045,'Formal series through seventh order. No finite-amplitude validity range has been established.',color=ink,size=9)
fig.savefig(root/'seventh.png',dpi=170)
