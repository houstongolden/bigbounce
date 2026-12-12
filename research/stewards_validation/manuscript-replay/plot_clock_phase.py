"""Render the two signed reset curves from the first solver's receipt."""
from pathlib import Path
from ast import literal_eval
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Sans','font.size':9})
lines=Path('clock-phase.txt').read_text().splitlines()
windows=literal_eval(lines[15].split(' reset ')[2].split(' length')[0])
assert len(windows)==4
fig,axs=plt.subplots(2,1,figsize=(6.7,3.8),sharex=True)
fig.subplots_adjust(left=.11,right=.978,top=.91,bottom=.15,hspace=.42)
t=np.linspace(0,np.pi,4001)
c,s=np.cos(t),np.sin(t)
for ax,i,label,col,unit in zip(axs,[0,12],['Uniform field','Uniform expansion of the scalar flow'],['#164B7C','#9B3F18'],[6,4]):
    coeff=np.fromstring(lines[i].split(' reset ')[1],sep=' ')
    y=10**unit*(coeff@np.array([c**3,c*c*s,c*s*s,s**3]))
    for lo,hi in windows:
        ax.axvspan(lo/np.pi,hi/np.pi,color='#DFEBE9',lw=0)
    ax.axhline(0,c='#626D75',lw=.65)
    ax.plot(t/np.pi,y,c=col,lw=1.8)
    ax.set_xlim(0,1)
    ax.set_ylim(-max(abs(y))*1.12,max(abs(y))*1.12)
    ax.spines[['right','top']].set_visible(False)
    ax.set_title(label,loc='left',fontsize=9.5,color=col,fontweight='bold')
    ax.set_ylabel(r'$10^{%d}\,\mathcal{R}_3$'%unit)
    ax.tick_params(length=3,pad=3)
axs[0].set_title('Shaded   /   opposite signs',loc='right',fontsize=8.5)
axs[1].set_xlabel(r'Incoming phase offset $\theta/\pi$')
fig.savefig('clock-phase.pdf',metadata={'CreationDate':None})
fig.savefig('clock-phase.png',dpi=180)
