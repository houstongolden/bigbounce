"""Display model component contributions and the truncated broadband response."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

COLORS=['#667e92','#1f668d','#ad5d39']


def plot(result,model,summary,output):
    r=json.loads(result.read_text())
    template=json.loads(model.read_text())
    checks=json.loads(summary.read_text())
    fig,axes=plt.subplots(1,2,figsize=(11.8,5.5))
    fig.subplots_adjust(left=.10,right=.97,top=.73,bottom=.21,wspace=.34)
    fig.text(.10,.93,'A physical input template tests the DESI sign reversal',fontsize=19,
             fontweight='bold',color='#142538')
    q,h=template['relative_coefficients'][1:]
    fig.text(.10,.863,f'Linear cross-Kaiser at z = {template["z_eff"]:.3f} · input P2/P0 = {q:.3f} · P4/P0 = {h:.3f}',
             color='#45566a',fontsize=10)
    a,b=axes
    a.set_title('Registered narrow bands',loc='left',fontweight='bold')
    b.set_title('Combined input range 0.002–0.020 h/Mpc',loc='left',fontweight='bold',fontsize=10)
    for ax in axes:
        ax.axhline(0,color='#a8b7c5',linewidth=.9,zorder=0)
        ax.spines[['right','top']].set_visible(False)
    width=.63
    rows=sorted(checks['registered_narrow'],key=lambda row:(row['band'],row['geometry']))
    for index,row in enumerate(rows):
        positive,negative=0.,0.
        for ell,color,amount in zip((0,2,4),COLORS,row['contributions'],strict=True):
            start=positive if amount>=0 else negative
            a.bar(index,amount,bottom=start,width=width,color=color,label=f'Input P{ell}' if index==0 else None)
            positive+=amount if amount>0 else 0.
            negative+=amount if amount<0 else 0.
        value=row['total']
        lo,hi=row['simultaneous_95_interval']
        a.errorbar(index,value,yerr=[[value-lo],[hi-value]],marker='o',markersize=4,color='#172431',
                   capsize=3,label='Total' if index==0 else None)
    a.set_xticks(range(4),['Lower\nEndpoints','Lower\nMidpoint','Upper\nEndpoints','Upper\nMidpoint'])
    a.set_ylabel('Output P2 / fixed peak')
    handles,labels=a.get_legend_handles_labels()
    fig.legend(handles,labels,ncol=4,bbox_to_anchor=(.09,.826),loc='upper left',frameon=False,fontsize=8.5)
    for g,color,label in ((0,'#1f668d','Assignment-cell endpoints'),(1,'#ad5d39','Physical midpoint')):
        points=[row for row in checks['broadband'] if row['geometry']==g]
        x=np.array([row['output_k']*1000 for row in points])
        totals=np.array([row['total'] for row in points])
        intervals=np.array([row['simultaneous_95_interval'] for row in points])
        b.errorbar(x,totals,yerr=[totals-intervals[:,0],intervals[:,1]-totals],color=color,
                   marker='o',markersize=4,capsize=3,label=label)
    b.set_xlabel('Output k (10⁻³ h/Mpc)')
    b.set_ylabel('Output P2 / fixed peak')
    b.legend(frameon=False,fontsize=8,loc='best')
    fig.text(.10,.065,'The bands are power-weighted. The intervals quantify pair sampling on this mock.',
             color='#45566a',fontsize=9)
    fig.savefig(output,dpi=170,facecolor='white')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('result','model','summary','output'):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    plot(a.result,a.model,a.summary,a.output)
