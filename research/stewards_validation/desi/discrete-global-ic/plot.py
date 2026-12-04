"""Render the tested scalar mean-removal response and four measured Fourier windows."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
rows=json.loads((HERE/'results.json').read_bytes())['estimates']
wave=json.loads((HERE/'long-wave/results.json').read_bytes())['estimates'][-1]
fig, (left, right) = plt.subplots(1,2,figsize=(11.6,5.5))
fig.subplots_adjust(left=.09,right=.98,top=.78,bottom=.26,wspace=.34)
colors=['#196461','#a94622']
names=['NGC-low','NGC-high','SGC-low','SGC-high']
x=np.arange(len(names))
for ell, (offset,color) in enumerate(zip([-.16,.16],colors)):
    values=[rows[n+'-box1']['cases'][2]['subtraction_0_2'][ell][0]/1000 for n in names]
    left.bar(x+offset,values,width=.30,label=['Monopole','Quadrupole'][ell],color=color)
left.axhline(0,color='#555',lw=.8)
left.set_xticks(x,[n.replace('-','\n') for n in names])
left.set_ylabel('Term subtracted  [10³ (Mpc/h)³]')
left.set_title('A   First measured Fourier bin',loc='left',fontweight='bold')
left.set_ylim(-5.4, 11.9)
left.legend(frameon=False,loc='upper left',ncol=2,fontsize=9)
samples=wave['samples'][1:]
q=[s['q'] for s in samples]
for key,title,color,limit,marker in [('exact','Field-level mean removal',colors[0],wave['exact_q2_coefficient'],'o'),('rank_one','Rank-one subtraction',colors[1],wave['rank_one_q2_coefficient'],'s')]:
    right.plot(q,[s[key]/s['q']**2/1000 for s in samples],marker=marker,ms=4,label=title,color=color,linestyle='-' if key=='exact' else '--',markerfacecolor='none' if key=='rank_one' else color)
    right.plot(q[:2],[limit/1000]*2,ls=':',color=color,lw=1)
right.set_xscale('log')
right.set_xlabel('Input wavenumber q  [h/Mpc]')
right.set_ylabel('Response / q²  [10³ (Mpc/h)²]')
right.set_title('B   Approach to a uniform wave',loc='left',fontweight='bold')
right.legend(frameon=False,loc='best',fontsize=9)
for axis in [left,right]:
    axis.spines[['top','right']].set_visible(False)
    axis.tick_params(axis='both',labelsize=9)
fig.text(.09,.94,'How estimating the survey mean changes large-scale power',fontsize=17,weight='bold')
fig.text(.09,.86,'DESI development mock 1  ·  658 output modes at 0.002 ≤ k < 0.004 h/Mpc',fontsize=11)
fig.text(.09,.08,'A   Native window and modeled input fNL = +100, 9000 Mpc/h box.\nB   Scalar NGC low mask, 96³ cells and six signed input directions. Values are deterministic geometry tests.',fontsize=10)
fig.savefig(HERE/'mean-response.png',dpi=160,facecolor='white')
