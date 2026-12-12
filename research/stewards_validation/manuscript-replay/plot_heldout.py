"""One point per fixed test wave, in ascending phase order down each strip."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
x = np.loadtxt(root/'heldout-data.txt',usecols=(1,2,3,4,5,6,7)).reshape(16,5,7)
for i,block in enumerate(x):
    assert np.all(block[:,0]==i)
    np.testing.assert_allclose(block[:,1],(i+.5)*np.pi/16)
    np.testing.assert_array_equal(block[:,2],[0,.1,1,10,np.inf])
    assert np.all(np.diff(block[:,3:5],axis=0)<=1e-13)
    np.testing.assert_allclose(block[:,4]/block[:,3],block[:,5])
    np.testing.assert_allclose(np.abs(block[:,4]-block[:,3])/2,block[:,6])

ink,teal,rust = '#102b42','#006860','#a33a16'
fig,ax = plt.subplots(figsize=(8,5))
fig.subplots_adjust(left=.18,right=.82,top=.75,bottom=.19)
fig.text(.04,.91,'The later sample helps some waves and hurts others',weight='bold',color=ink,size=14)
fig.text(.04,.84,'Separation after fitting the free coefficients  /  16 new phases per row',color=ink,size=11)
labels = ['Frozen','0.1×','1×','10×','Unlimited']
ax.axvline(1,color='#88989d',lw=.9)
for j,y in enumerate(x[:,:,5].T):
    height = 4-j-np.linspace(-.34,.34,len(y))
    ax.scatter(y,height,c=np.where(y>1,teal,rust),s=19,linewidths=0)
    ax.text(25,4-j,f'{np.median(y):.3f}×',va='center',color=ink,weight='bold')
ax.set_xscale('log')
ax.set_xlim(.43,22)
ax.set_ylim(-.55,4.55)
ax.set_xticks([.5,1,2,4,8,16],['0.5','1','2','4','8','16'])
ax.set_yticks(range(5),labels[::-1])
ax.tick_params(which='both',length=0,labelsize=10,pad=6,colors=ink)
ax.spines[:].set_visible(False)
ax.text(25,4.67,'Median',fontsize=10,color=ink)
ax.text(.27,4.67,'Input cap',ha='right',fontsize=10,color=ink)
ax.set_xlabel('New / original residual length  ·  logarithmic scale',labelpad=8,color=ink)
fig.text(.04,.043,'Rust favors the original field. Teal favors −0.01590. Each strip runs from low to high phase, top to bottom.',
         color=ink,size=9)
fig.savefig(root/'heldout.png',dpi=180)
