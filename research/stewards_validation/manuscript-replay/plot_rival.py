"""Residual fractions in three disjoint windows, using fixed coefficients."""
from check_rival import data,root
import matplotlib.pyplot as plt
import numpy as np

ink,teal,rust='#172f40','#006b68','#ab4319'
fig,ax = plt.subplots(figsize=(8.7,4.9))
fig.subplots_adjust(left=.32,right=.94,bottom=.25,top=.72)
fig.text(.045,.895,'Which incoming data can mimic the curvature history?',size=15,weight='bold',color=ink)
fig.text(.045,.81,'Residual norm as a percentage of the target   ·   Reference shear and fixed wave direction',size=10,color=ink)
for i,(name,col,marker) in enumerate([('Earlier',rust,'<'),('Fit window',ink,'o'),('Later',teal,'>')]):
    ratios = []
    j = [5,3,7][i]
    for rule in ['free','tensor','entry','momentum','both']:
        v = data['DOP853',1.,'locked',rule]
        ratios.append(100*v[j+1]/v[j])
    ax.scatter(ratios,np.arange(5)+.18*(i-1),s=45,marker=marker,color=col,label=name,zorder=3)
ax.set_xscale('log')
ax.set_xlim(.0006,225)
ax.set_ylim(4.5,-.5)
ax.set_xticks([.001,.01,.1,1,10,100],['0.001%','0.01%','0.1%','1%','10%','100%'])
ax.set_yticks(range(5),['Free tensor only','Scalar momentum only','Match incoming pair','Free tensor + momentum','Free tensor + scalar pair'])
ax.tick_params(which='both',length=0,pad=8,colors=ink)
ax.grid(axis='x',color='#e1e8e8')
ax.spines[:].set_visible(False)
fig.legend(loc='lower left',bbox_to_anchor=(.02,.02),frameon=False,ncol=3,labelcolor=ink)
fig.text(.55,.065,'Smaller values mean closer agreement.',size=9,color=ink)
fig.savefig(root/'rival.png',dpi=180)
