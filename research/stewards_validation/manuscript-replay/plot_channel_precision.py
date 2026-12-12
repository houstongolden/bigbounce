"""Closed form and direct fits for an additional mode-six momentum."""
from check_channel_precision import data,root,weights,distance
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ink,teal,rust='#172f40','#006b68','#ab4319'
fig,ax=plt.subplots(figsize=(8.6,4.7))
fig.subplots_adjust(left=.11,right=.95,bottom=.26,top=.70)
fig.text(.04,.89,'How much does the seventh harmonic add?',size=16,weight='bold',color=ink)
fig.text(.04,.80,'Residual after refitting the competing wave   ·   Reference shear and fixed direction',size=10,color=ink)
grid = np.geomspace(.001,3,301)
v = data['DOP853',1.,'locked',1.]
ax.plot(grid,distance(v,grid),lw=2.5,c=teal,label='Scalar momentum, analytic')
for j,col,marker,label in [(0,teal,'o','Direct fit'),(1,rust,'D','Add scalar coordinate')]:
    ax.scatter(weights[1:],[data['Radau',1.,'locked',w][j] for w in weights[1:]],
               color=col,marker=marker,s=42,zorder=3,label=label)
ax.set_xscale('log')
ax.set_xticks([.001,.01,.1,1,3],['0.001','0.01','0.1','1','3'])
ax.set_ylim(0,.182)
ax.set_yticks([0,.05,.1,.15])
ax.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
ax.tick_params(which='both',length=0,pad=7,colors=ink)
ax.spines[:].set_visible(False)
ax.grid(axis='y',color='#e1e8e8')
ax.set_xlabel('Weight on harmonic 7 relative to harmonic 5',color=ink,labelpad=7)
fig.legend(loc='lower left',bbox_to_anchor=(.015,.015),ncol=3,frameon=False,labelcolor=ink)
fig.savefig(root/'channel-precision.png',dpi=180)
