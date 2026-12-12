"""Visualize clock ambiguity and signed phase coverage on disjoint branches."""
from clock_epoch import trajectory,score,turn,partner,end,sol,rate
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
mpl.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Sans','font.size':9})
read=trajectory('DOP853',0.)
fig,(a,b)=plt.subplots(1,2,figsize=(7.05,3.25),gridspec_kw=dict(width_ratios=[1,1.25]))
fig.subplots_adjust(left=.095,right=.97,bottom=.2,top=.82,wspace=.34)
blue,red='#195C80','#AA4614'
base=sol(end)[0]
for ax in (a,b):
    ax.spines[['right','top']].set_visible(False)
    ax.tick_params(length=3)
    ax.set_xlabel(r'Field label $\phi$')
a.set_title('A    Same expansion, two epochs',loc='left',fontsize=9.2,weight='bold',pad=12)
b.set_title('B    Opposite signs across phase',loc='left',fontsize=9.2,weight='bold',pad=12)
a.set_ylabel(r'$10^9\,(H-H_{\rm exit})$')
a.axhline(0,c='#56636B',lw=.7,ls='--')
a.set_ylim(-7,8)
a.set_xlim(.09135,.09365)
a.set_xticks([.0915,.0925,.0935])
b.set_ylim(0,100)
b.set_xlim(.079,.161)
b.set_xticks([.08,.10,.12,.14,.16])
b.set_yticks([0,25,50,75,100],['0','25','50','75','100%'])
b.axvline(turn,ls=':',lw=1,c='#555555')
for color,q,left,right,start,stop in [(blue,partner,.09135,turn,.08,turn-1e-7),(red,end,turn,.09365,turn+1e-7,.16)]:
    u=np.linspace(left,right,201)
    a.plot(u,[(sol(t)[0]-base)*1e9 for t in u],color=color,lw=1.7)
    a.scatter(q,0,c=color,zorder=5,s=24)
    x=np.linspace(start,stop,501)
    yy=np.array([100*score(read,t)[2] for t in x])
    b.plot(x,yy,lw=1.7,color=color)
    b.scatter(q,100*score(read,q)[2],s=26,c=color,zorder=5)
a.text(.09165,-2.1,'Rising',color=blue,ha='left')
a.text(.0931,-2.1,'Falling',color=red,ha='right')
b.text(.097,87,'83.19%',color=red)
b.text(.096,12,'15.05%',color=blue)
fig.savefig('clock-epoch.pdf',metadata={'CreationDate':None})
fig.savefig('clock-epoch.png',dpi=180)
