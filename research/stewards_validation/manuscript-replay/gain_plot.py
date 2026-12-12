"""Render the recorded perpendicular long-wavelength comparisons."""
import numpy as np
import matplotlib.pyplot as plt
rows = np.loadtxt('gain-pole.txt',skiprows=1)
data = rows[rows[:,0]==90][::-1]
r = data[:,4]
fig,ax = plt.subplots(figsize=(9,4.9),layout='constrained')
ink = '#152F46'
for gain,label,color,style in [
    (data[:,5]/r**3,'Raw momentum','#A73F28','o-'),
    (data[:,8],'Boundary term removed','#00695C','s--'),
    (data[:,7],'Metric and rate','#3547A0','^:')]:
    ax.loglog(r,gain,style,lw=2,ms=6,color=color)
    ax.text(.109,gain[-1],label,va='center',color=color,fontsize=10)
ax.set_xticks(r,[str(x) for x in r])
ax.minorticks_off()
ax.set_yticks(10.**np.arange(2,10),['100','1k','10k','100k','1M','10M','100M','1B'])
ax.set_xlim(.011,.32)
ax.spines[['top','right']].set_visible(False)
ax.set_xlabel('Incoming physical wavenumber / |H at entry|')
ax.set_ylabel('Largest exit / entry norm ratio')
ax.set_title('Same evolution, different measures of amplification',loc='left',fontsize=16,fontweight='bold',color=ink,pad=15)
fig.savefig('gain.png',dpi=160)
