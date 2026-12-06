"""Show upper and lower thresholds by estimator sight line."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, FormatStrFormatter

SHORT=['Assignment-cell endpoints','Physical endpoints','Pair midpoint','Angular bisector']


def plot(path,summary,output):
    d=json.loads(path.read_text())
    r=json.loads(summary.read_text())
    figure,axes=plt.subplots(1,2,figsize=(10.4,5.25))
    figure.subplots_adjust(top=.71,bottom=.215,left=.25,right=.955,wspace=.22)
    figure.text(.11,.925,'Does the output sight line change the DESI reversal?',
                fontsize=18.5,color='#142538',fontweight='bold')
    figure.text(.11,.858,'One released mock · common pairs · fixed midpoint input quadrupole',
                color='#45566a',fontsize=10)
    for i,ax in enumerate(axes):
        ax.set_title(('Lower input band','Upper input band')[i],loc='left',fontweight='bold')
        ax.set_yticks(range(4),SHORT if i==0 else [])
        ax.set_ylim(-.4,3.4)
        ax.invert_yaxis()
        ax.tick_params(axis='y',length=0,pad=8)
        ax.spines[['left','right','top']].set_visible(False)
        ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.xaxis.set_major_formatter(FormatStrFormatter('%.3f'))
        ax.grid(axis='x',alpha=.22)
        ax.set_xlabel('Input P2/P0 at zero output')
        rows=[item for item in r['registered'] if item['band']==i and item['ratio'] is not None]
        color=('#145b83','#a94f2c')[i]
        ax.plot([row['ratio'] for row in rows],[row['geometry'] for row in rows],lw=1.3,c=color)
        for row in rows:
            low,high=row['ratio_joint_95']
            val=row['ratio']
            ax.errorbar(val,row['geometry'],xerr=[[val-low],[high-val]],color=color,
                        marker='o',markersize=5,capsize=3,zorder=3)
    k=d['output_k'][1]
    figure.text(.11,.07,f'Output k = {k:.6f} h/Mpc. Joint 95% intervals retain shared-pair covariance.',
                color='#45566a',fontsize=9)
    figure.savefig(output,dpi=170,facecolor='white')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('result','summary','output'):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    plot(a.result,a.summary,a.output)
