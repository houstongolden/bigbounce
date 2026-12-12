"""Compare two wave-direction choices across eight sampled backgrounds."""
from check_transport_window import data,root,factors
import matplotlib.pyplot as plt

ink,teal,rust='#172f40','#006b68','#ab4319'
fig,ax=plt.subplots(figsize=(8,4.5))
fig.subplots_adjust(left=.11,right=.95,bottom=.24,top=.69)
fig.text(.05,.9,'Can a free tensor reproduce the full time window?',weight='bold',size=15,color=ink)
fig.text(.05,.815,'Residual norm after the best free fit, as a percentage of the original pair norm',size=10,color=ink)
for label,color,marker,name in [('root',rust,'D','Follow matching failure'),('locked',teal,'o','Fix wave direction')]:
    points = [data['DOP853',f,.001,128,label,'kinetic'] for f in factors]
    ax.scatter(factors,[100*p[2]/p[0] for p in points],color=color,marker=marker,
               s=54 if label=='root' else 32,label=name,zorder=2)
ax.set_ylim(50,102)
ax.set_yticks(range(50,101,10))
ax.set_xticks([-1,0,.5,1,1.5,2])
ax.yaxis.set_major_formatter('{x:g}%')
ax.grid(axis='y',color='#e1e8e8')
ax.tick_params(length=0,pad=7,colors=ink)
ax.spines[:].set_visible(False)
ax.set_xlabel('Bounce shear / reference shear',labelpad=6,color=ink)
fig.legend(loc='upper left',bbox_to_anchor=(.025,.78),ncol=2,frameon=False,labelcolor=ink)
fig.text(.05,.038,'Field half-width 0.001   ·   Points overlap at reference shear. A larger residual means a poorer fit.',size=9,color=ink)
fig.savefig(root/'transport-window.png',dpi=200)
