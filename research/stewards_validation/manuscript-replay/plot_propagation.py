"""Signed response controls. Markers are samples, not a fitted curve."""
from check_propagation import root,waves,factors
import matplotlib.pyplot as plt

ink,teal,rust='#172f40','#006b68','#ab4319'
fig,(a,b) = plt.subplots(1,2,figsize=(10,4.8))
fig.subplots_adjust(left=.09,right=.96,bottom=.25,top=.69,wspace=.38)
fig.text(.035,.9,'The exit slope depends on how the incoming wave is chosen',weight='bold',size=15,color=ink)
fig.text(.035,.81,'Fifth-order curvature slope divided by the freely transported incoming slope  ·  Percent',size=11,color=ink)
for label,color,marker,title in [('root',rust,'D','Follow matching failure'),('locked',teal,'o','Fix wave direction')]:
    for ax,xs in [(a,factors),(b,[1,1.05,1.1])]:
        ys = []
        for f in xs:
            v = waves['DOP853',f,label,'kinetic']
            ys.append(100*v[11]/v[13])
        ax.scatter(xs,ys,c=color,s=42,marker=marker,label=title,zorder=3)
for ax,xticks,title in [(a,[-1,0,1,2],'Eight backgrounds'),(b,[1,1.05,1.1],'Near the reference shear')]:
    ax.axhline(0,color='#809198',lw=1)
    ax.set_xticks(xticks)
    ax.margins(x=.11,y=.15)
    ax.set_title(title,loc='left',color=ink,fontsize=11,weight='bold')
    ax.tick_params(length=0,pad=6,colors=ink)
    ax.spines[:].set_visible(False)
    ax.set_xlabel('Bounce shear / reference shear',color=ink,labelpad=6)
    ax.yaxis.set_major_formatter('{x:g}%')
fig.legend(*a.get_legend_handles_labels(),loc='lower left',bbox_to_anchor=(.02,.005),frameon=False,ncol=2,labelcolor=ink)
fig.text(.57,.042,'At factor 1 the two preparations coincide.',size=9,color=ink)
fig.savefig(root/'propagation.png',dpi=190)
