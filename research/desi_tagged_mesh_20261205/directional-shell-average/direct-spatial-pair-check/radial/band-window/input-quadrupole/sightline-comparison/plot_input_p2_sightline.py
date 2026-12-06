"""Show what changes with the input LOS convention at one fixed output bin."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter, MaxNLocator


def plot(result, verification,output):
    r=json.loads(result.read_text())
    record=json.loads(verification.read_text())
    titles=('Lower input band','Upper input band')
    names=('Symmetric endpoints','Physical midpoint','Angular bisector')
    labels=[('QSO first','#145b82',-.10),('LRG first','#a74c2b',.10)]
    figure,axes=plt.subplots(1,2,figsize=(10.8,5.3))
    figure.subplots_adjust(top=.69,bottom=.20,left=.218,right=.96,wspace=.27)
    figure.text(.115,.925,'Input sight lines shift the DESI cancellation threshold',
                color='#142538',fontweight='bold',fontsize=19)
    figure.text(.115,.86,'Common catalogue pairs · fixed output estimator · one released mock',
                color='#45566a',fontsize=10)
    for i,panel in enumerate(axes):
        panel.set_title(titles[i],loc='left',fontweight='bold')
        panel.spines[['right','top','left']].set_visible(False)
        panel.tick_params(axis='y',length=0,pad=8)
        panel.set_yticks(range(3),names if i==0 else [])
        panel.set_ylim(-.42,2.42)
        panel.invert_yaxis()
        panel.grid(axis='x',alpha=.25)
        panel.xaxis.set_major_formatter(FormatStrFormatter('%.3f'))
        panel.xaxis.set_major_locator(MaxNLocator(6))
        panel.set_xlabel('Input P2/P0 at zero output')
        for j,(label,color,shift) in enumerate(labels,start=1):
            cells=[row for row in record['registered'] if row['band']==i and row['order']==j]
            valid=[row for row in cells if row['root'] is not None]
            if valid:
                panel.plot([row['root'] for row in valid],[row['convention']+shift for row in valid],
                           color=color,lw=1,zorder=2,label=label)
            for row in valid:
                value=row['root']
                lo,hi=row['root_joint_interval']
                panel.errorbar(value,row['convention']+shift,xerr=[[value-lo],[hi-value]],
                               color=color,marker='o',markersize=4,capsize=2,zorder=3)
    lines,words=axes[0].get_legend_handles_labels()
    figure.legend(lines,words,loc='upper left',bbox_to_anchor=(.107,.818),frameon=False,ncol=2)
    output_k=r['output_k'][r['primary_output_index']]
    figure.text(.115,.065,f'Output k = {output_k:.6f} h/Mpc. Approximate joint 95% intervals describe pair sampling.',
                color='#45566a',fontsize=9)
    figure.savefig(output,dpi=170,facecolor='white')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('result','verification','output'):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    plot(a.result,a.verification,a.output)
