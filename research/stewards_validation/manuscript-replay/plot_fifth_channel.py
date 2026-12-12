"""Separate fits with or without the seventh-harmonic control."""
from check_fifth_channel import fractions,root
import matplotlib.pyplot as plt
import numpy as np

ink,teal,rust='#172f40','#006b68','#ab4319'
fig,ax = plt.subplots(figsize=(9.2,4.7))
fig.subplots_adjust(left=.32,right=.955,bottom=.28,top=.71)
fig.text(.045,.89,'A seventh harmonic exposes a close fifth-harmonic fit',size=15,weight='bold',color=ink)
fig.text(.045,.80,'Residual norm relative to the target   ·   Reference shear and fixed incoming direction',size=10,color=ink)
for i,(name,color,marker) in enumerate([('Measure harmonic 5',teal,'o'),('Measure 5 and 7 together',rust,'D')]):
    values = [100*fractions('DOP853',1.,'locked',k)[i,0] for k in [2,3,4]]
    ax.scatter(values,np.arange(3)+(i-.5)*.23,c=color,marker=marker,s=58,label=name,zorder=3)
ax.set_xscale('log')
ax.set_xlim(.00006,40)
ax.set_ylim(2.45,-.45)
ax.set_xticks([.0001,.001,.01,.1,1,10],['0.0001%','0.001%','0.01%','0.1%','1%','10%'])
ax.set_yticks(range(3),['Free tensor waves','Add mode 6 momentum','Add mode 6 pair instead'])
ax.tick_params(which='both',length=0,pad=9,colors=ink)
ax.grid(axis='x',color='#e1e8e8')
ax.spines[:].set_visible(False)
fig.legend(loc='lower left',bbox_to_anchor=(.02,.075),frameon=False,ncol=2,labelcolor=ink)
fig.text(.045,.04,'Each fit uses the same central time window. The last two rows allow an extra scalar input at fourth order.',size=9,color=ink)
fig.savefig(root/'fifth-channel.png',dpi=190)
