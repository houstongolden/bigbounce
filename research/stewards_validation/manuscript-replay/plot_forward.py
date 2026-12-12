"""Phase length chart from the checked fitted intervals and direct solutions."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from forward_map import records, run

root = Path(__file__).resolve().parent
file = root/'forward-data.txt'
data = records(file)
intervals = run(file)
ink,active,neutral = '#112b40','#006b68','#dce4e8'
fig,ax = plt.subplots(figsize=(8,4.1))
fig.subplots_adjust(left=.27,right=.88,bottom=.21,top=.75)
fig.text(.04,.91,'When does the choice of initial data reverse the sign?',weight='bold',color=ink,size=14)
fig.text(.04,.842,'Absolute gap derivative at the exit   /   Each bar spans one half-turn',color=ink,size=10)
for i,((a,b),label) in enumerate(zip(intervals,['Kinetic at order 2','Expansion at order 2','Change both orders'])):
    y = 2-i
    ax.barh(y,np.pi,height=.38,color=neutral)
    total = 0.
    for lo,hi in intervals[a,b]:
        ax.barh(y,hi-lo,left=lo,height=.38,color=active)
        total += hi-lo
    ax.text(-.08,y,label,ha='right',va='center',color=ink,size=10)
    ax.text(np.pi+.06,y,f'{100*total/np.pi:.1f}%',va='center',color=active,weight='bold')
    for (_,t),rows in data.items():
        def sign(name):
            z = rows[name]
            return np.sign(z[1:3]@z[3:])
        ax.scatter(t,y-.31,color=active if sign(a)!=sign(b) else '#899aa4',s=12,linewidths=0)
ax.set(xlim=(0,np.pi),ylim=(-.53,2.4),yticks=[])
ax.set_xticks(np.linspace(0,np.pi,5),['0','π/4','π/2','3π/4','π'])
ax.tick_params(length=0,colors=ink)
ax.spines[:].set_visible(False)
fig.text(.04,.042,'Incoming phase (rad)     •     Teal indicates opposite signs. Dots mark direct tests. Bars show fitted intervals.',
         color=ink,size=9)
fig.savefig(root/'forward.png',dpi=180)
